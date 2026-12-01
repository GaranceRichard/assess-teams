"""Real worker contention, including the boundary after irreversible SMTP."""

import sqlite3
from contextlib import closing
from datetime import date, timedelta

from tests.sqlite_contention_harness import Peers, result, verify
from tests.sqlite_contention_process import receive


def workers(case, path, data):
    if case == "due_workers":
        due_workers(path, data)
    elif case in {"archive_before_due", "due_before_archive"}:
        archive_and_due(path, data, archive_first=case == "archive_before_due")
    elif case == "workers_same_job":
        same_job(path, data)
    elif case == "smtp_not_replayable":
        after_smtp(path, data)
    else:
        retry(path, data, case)


def retry(path, data, case):
    exhausted = case == "retry_exhausted"
    invalidated = case == "retry_rechecks"
    with Peers(path) as peers:
        worker = peers.start("password", data)
        holder = peers.start(
            "reader" if case == "retry_commit" else "writer", {**data, "invalidate": invalidated}
        )
        holder.send("go")
        receive(holder, "held")
        worker.send("go")
        receive(worker, "write_attempt")
        receive(worker, "retry")
        if exhausted:
            worker.send("continue")
            receive(worker, "retry")
            worker.send("continue")
            assert "base est occupée" in result(worker)
        holder.send("continue")
        assert result(holder) == "released"
        if not exhausted:
            worker.send("continue")
            if invalidated:
                assert result(worker) == "skipped"
            else:
                receive(worker, "smtp")
                worker.send("continue")
                assert result(worker) == "sent"
    verify(path, password="pending" if exhausted else "failed" if invalidated else "sent")


def same_job(path, data):
    with Peers(path) as peers:
        first = peers.start("password_hold", data)
        second = peers.start("password", data)
        first.send("go")
        receive(first, "write_attempt")
        receive(first, "written")
        second.send("go")
        receive(second, "write_attempt")
        receive(second, "retry")
        first.send("continue")
        receive(first, "smtp")
        second.send("continue")
        assert result(second) == "skipped"
        first.send("continue")
        assert result(first) == "sent"
    verify(path, password="sent")


def after_smtp(path, data):
    with Peers(path) as peers:
        worker = peers.start("email", data)
        holder = peers.start("writer", data)
        worker.send("go")
        receive(worker, "write_attempt")
        receive(worker, "smtp")  # Claim is durable; sending must never be replayed.
        holder.send("go")
        receive(holder, "held")
        worker.send("continue")
        assert "base est occupée" in result(worker)
        holder.send("continue")
        assert result(holder) == "released"
    verify(path, email="sending")


def due_workers(path, data):
    with Peers(path) as peers:
        first = peers.start("due_hold", data)
        second = peers.start("due", data)
        first.send("go")
        receive(first, "write_attempt")
        receive(first, "written")
        second.send("go")
        receive(second, "write_attempt")
        receive(second, "retry")
        first.send("continue")
        assert result(first) is True
        second.send("continue")
        assert result(second) is False
    verify(path)
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT count(*) FROM assessments_evaluationrun").fetchone() == (1,)
        assert db.execute(
            "SELECT next_due_date FROM assessments_evaluationschedule"
        ).fetchone() == (None,)
        assert db.execute("SELECT count(*) FROM notifications_emailnotification").fetchone() == (2,)


def archive_and_due(path, data, *, archive_first):
    with closing(sqlite3.connect(path)) as db, db:
        initial_date = db.execute("SELECT due_date FROM assessments_evaluationrun").fetchone()[0]
        due = (date.fromisoformat(initial_date) + timedelta(days=1)).isoformat()
        db.execute("UPDATE assessments_evaluationschedule SET next_due_date = ?", (due,))
    data = {**data, "due": due}

    with Peers(path) as peers:
        worker = peers.start("due_preselected" if archive_first else "due_hold", data)
        archive = peers.start("api_archive_hold" if archive_first else "api_archive_wait", data)
        worker.send("go")
        if archive_first:
            receive(worker, "selected")
            archive.send("go")
            receive(archive, "write_attempt")
            receive(archive, "written")
            worker.send("continue")
            receive(worker, "write_attempt")
            receive(worker, "retry")
            archive.send("continue")
            assert result(archive)[0] == 204
            worker.send("continue")
            assert result(worker) is False
        else:
            receive(worker, "write_attempt")
            receive(worker, "written")
            archive.send("go")
            receive(archive, "archive_open")
            worker.send("continue")
            assert result(worker) is True
            archive.send("continue")
            receive(archive, "write_attempt")
            assert result(archive)[0] == 204
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        assert db.execute("SELECT is_active FROM teams_team").fetchone() == (0,)
        assert db.execute(
            "SELECT next_due_date FROM assessments_evaluationschedule"
        ).fetchone() == (due if archive_first else None,)
        dates = db.execute("SELECT due_date FROM assessments_evaluationrun ORDER BY due_date")
        assert dates.fetchall() == (
            [(initial_date,)] if archive_first else [(initial_date,), (due,)]
        )
        intents = db.execute(
            "SELECT state, attempts FROM notifications_emailnotification WHERE schedule_id = ?",
            (data["schedule"],),
        )
        assert intents.fetchall() == ([] if archive_first else [("pending", 0)])
        assert db.execute("SELECT action, team_id FROM journals_activityentry").fetchall() == [
            ("team_archived", data["team"]),
        ]
