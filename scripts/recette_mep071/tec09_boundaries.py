"""Transaction-local witnesses for the two approved TEC-09 operations."""

import json
from contextlib import contextmanager
from unittest.mock import patch

from inputs import require
from peers import emit, pause
from snapshot import project

CASES = {"double_finalize", "commit_rollback"}
WRITES = {
    'UPDATE "assessments_evaluationrun"': "completion",
    'UPDATE "identities_organization"': "organization",
    'UPDATE "assessments_evaluationfamily"': "counter",
    'INSERT INTO "assessments_evaluation"': "version",
    'INSERT INTO "assessments_question"': "questions",
    'INSERT INTO "journals_activityentry"': "activity",
}


class TransactionProbe:
    def __init__(self, channel, connection, case, permit):
        self.channel = channel
        self.connection = connection
        self.case = case
        self.organizations = permit.organizations
        self.transaction = None
        self.run = None
        self.checks = []
        self.finished = False

    def bind(self):
        native = self.connection.connection
        if self.transaction is None:
            self.transaction = native
        require(
            native is self.transaction and native.in_transaction and not self.finished,
            "TRANSACTION_CHANGED",
        )
        return native

    def observe_reads(self, stack):
        from assessments.application import taking
        from django.db.models import QuerySet

        locked = taking.locked_evaluation_run
        exists = QuerySet.exists

        def read(run, actor):
            current = locked(run, actor)
            self.bind()
            require(self.run is None, "REPEATED_RUN_READ")
            self.run = {"run": current.pk, "actor": actor.pk, "state": current.state}
            return current

        def check(query):
            result = exists(query)
            if self.run and query.model is taking.EvaluationRunQuestion:
                self.bind()
                where = query.query.where
                require(where.connector == "AND" and not where.negated, "NOTE_FILTER")
                filters = [
                    (term.lhs.target.name, term.lookup_name, term.rhs)
                    for term in where.children
                ]
                expected = [("run", "exact", self.run["run"])]
                if self.checks:
                    expected.append(("score", "isnull", True))
                require(filters == expected, "NOTE_FILTER")
                self.checks.append(result)
            return result

        stack.enter_context(patch.object(taking, "locked_evaluation_run", read))
        stack.enter_context(patch.object(QuerySet, "exists", check))

    @contextmanager
    def native_error(self, phase):
        from config.sqlite_contention import is_sqlite_busy
        from django.db import OperationalError

        try:
            yield
        except OperationalError as error:
            if is_sqlite_busy(error):
                emit(
                    self.channel,
                    "busy",
                    phase=phase,
                    code=error.__cause__.sqlite_errorcode,
                )
            raise

    def sql(self, execute, query, params, many, context):
        query_text = query.lstrip()
        if not query_text.upper().startswith(
            ("UPDATE ", "INSERT ", "DELETE ", "REPLACE ")
        ):
            return execute(query, params, many, context)
        if self.finished and query.startswith('INSERT INTO "journals_logentry"'):
            return execute(query, params, many, context)
        self.bind()
        require(self.connection.in_atomic_block, "OUTSIDE_ATOMIC")
        kind = next((v for k, v in WRITES.items() if query_text.startswith(k)), None)
        require(kind, "UNEXPECTED_MUTATION")
        if kind == "completion":
            require(
                self.run
                and self.checks == [True, False]
                and params[-1] == self.run["run"],
                "INCOMPLETE_RUN_READ",
            )
            pause(
                self.channel,
                "run_read",
                **self.run,
                has_notes=self.checks[0],
                missing=self.checks[1],
            )
        emit(self.channel, "write_attempt", kind=kind, atomic=True)
        with self.native_error(kind):
            result = execute(query, params, many, context)
        self.bind()
        emit(self.channel, "written", kind=kind)
        return result

    def observe_commit(self, original):
        def commit():
            if self.finished:
                return original()
            # Read through the same native handle after RETURNING was consumed.
            state = project(self.bind(), self.organizations)
            fields = ["journal"]
            if self.case == "double_finalize":
                fields.append("runs")
            else:
                fields.extend(("versions", "families", "questions"))
            selected = {key: state[key] for key in fields}
            pause(
                self.channel,
                "before_commit",
                state=json.loads(json.dumps(selected, default=str)),
            )
            self.bind()
            emit(self.channel, "commit_attempt")
            with self.native_error("commit"):
                result = original()
            self.finish("committed")
            return result

        return commit

    def finish(self, event):
        require(
            self.connection.connection is self.transaction
            and not self.transaction.in_transaction,
            "TRANSACTION_NOT_CLOSED",
        )
        self.finished = True
        emit(self.channel, event)

    def observe_rollback(self, original):
        def rollback():
            if self.finished:
                return original()
            self.bind()
            result = original()
            self.finish("rolled_back")
            return result

        return rollback
