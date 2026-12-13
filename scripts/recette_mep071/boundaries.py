"""Temporary transaction, logging and SMTP observation in owned peers."""

import logging
from unittest.mock import patch

from inputs import require
from peers import emit, pause


class ContentionLog(logging.Handler):
    def __init__(self, channel, connection, hold):
        super().__init__()
        self.channel = channel
        self.connection = connection
        self.hold = hold

    def emit(self, record):
        names = (
            "operation",
            "outcome",
            "attempt",
            "elapsed_ms",
            "sqlite_code",
            "correlation_id",
        )
        if (
            record.msg
            != "sqlite_contention operation=%s outcome=%s attempt=%s elapsed_ms=%s "
            "sqlite_code=%s correlation_id=%s"
        ):
            return
        event = dict(zip(names, record.args, strict=True))
        event["correlation_id"] = str(event["correlation_id"])
        emit(self.channel, "sqlite", **event)
        if self.hold == "retry" and event["outcome"] == "retry_after_rollback":
            require(
                self.connection.get_autocommit()
                and not self.connection.in_atomic_block,
                "RETRY_NOT_OUTSIDE_ROLLBACK",
            )
            pause(self.channel, "retry")


class Boundaries:
    def __init__(self, channel, connection, hold):
        self.channel = channel
        self.connection = connection
        self.hold = hold
        self.first_write = False
        self.run_read = False
        self.first_commit = True

    def sql(self, execute, query, params, many, context):
        writing = query.lstrip().upper().startswith(("UPDATE ", "INSERT ", "DELETE "))
        if writing and not self.first_write and '"journals_logentry"' not in query:
            self.first_write = True
            emit(self.channel, "write_attempt", atomic=self.connection.in_atomic_block)
        result = execute(query, params, many, context)
        if (
            not self.run_read
            and self.connection.in_atomic_block
            and not writing
            and '"assessments_evaluationrun"' in query
        ):
            self.run_read = True
            emit(self.channel, "snapshot_read")
        return result

    def observe_commit(self, original):
        def commit():
            if self.first_write:
                if self.first_commit and self.hold == "commit":
                    pause(self.channel, "before_commit")
                self.first_commit = False
                emit(self.channel, "commit_attempt")
            result = original()
            if self.first_write:
                emit(self.channel, "committed")
            return result

        return commit

    def observe_rollback(self, original):
        def rollback():
            result = original()
            if self.first_write:
                emit(self.channel, "rolled_back")
            return result

        return rollback


def observe_source(stack, channel):
    from assessments.adapters.api import version_views

    original = version_views.manageable_evaluation

    def source(*args, **kwargs):
        result = original(*args, **kwargs)
        pause(channel, "source_read")
        return result

    stack.enter_context(patch.object(version_views, "manageable_evaluation", source))


def observe_smtp(stack, channel, connection, hold):
    from django.core.mail import EmailMessage

    original = EmailMessage.send

    def send(message, *args, **kwargs):
        require(not connection.in_atomic_block, "SMTP_INSIDE_TRANSACTION")
        recipients = [
            email.rsplit("@", 1)[-1].lower() for email in message.recipients()
        ]
        require(
            recipients and all(host.endswith(".test") for host in recipients),
            "SMTP_FICTITIOUS_RECIPIENT_REQUIRED",
        )
        if hold == "smtp_before":
            pause(channel, "smtp_before")
        result = original(message, *args, **kwargs)
        if result:
            if hold == "smtp":
                pause(channel, "smtp_accepted")
            else:
                emit(channel, "smtp_accepted")
        return result

    stack.enter_context(patch.object(EmailMessage, "send", send))
