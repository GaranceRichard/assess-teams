"""TEC-08 proof on both SQLite contention boundaries."""

import json
import sqlite3
from contextlib import contextmanager
from socketserver import TCPServer
from threading import Thread
from types import SimpleNamespace
from unittest.mock import Mock

import contention
import pytest
from inputs import Refusal, read_json
from inspect_db import readonly
from metrics import Evidence
from scenarios import execute
from test_bank_extras import SMTP, child
from test_instruments import dump
from test_peers import BACKEND, DEPENDENCIES, bank  # noqa: F401


@pytest.mark.parametrize("mode", ["writer", "reader"])
@pytest.mark.parametrize("value", ["discarded", "skipped"])
def test_recheck_requires_discarded(monkeypatch, mode, value):
    worker, modifier, holder = Mock(), Mock(), Mock()
    monkeypatch.setattr(
        contention,
        "app",
        lambda _pool, _args, _permit, name, *_: (
            worker if name == "password" else modifier
        ),
    )
    monkeypatch.setattr(contention, "lock", lambda *_: holder)
    monkeypatch.setattr(contention, "trigger", Mock())
    monkeypatch.setattr(contention, "release", Mock())

    def until(_pool, peer, event):
        if event == "result":
            if peer is modifier:
                return {"status": 200, "busy": False}
            return {"status": 0, "busy": False, "value": value}
        return None

    monkeypatch.setattr(contention, "until", until)
    plan = {"first": {"password_job": 1, "target": 2}, "actors": [{}]}
    if value == "skipped":
        with pytest.raises(Refusal, match="^UNEXPECTED_WORKER_STATE$"):
            contention.retries(None, None, None, plan, "password", mode, "recheck")
    else:
        result = contention.retries(None, None, None, plan, "password", mode, "recheck")
        assert result["value"] == "discarded"
    modifier.channel.send.assert_called_once_with("go")
    assert worker.channel.send.call_args_list[-1].args == ("continue",)


@contextmanager
def recovery_relay(permit):
    with TCPServer(("127.0.0.1", 0), SMTP) as relay:
        relay.accepted = 0
        configuration = read_json(permit.configuration)
        configuration["smtp"].update(
            host="127.0.0.1", port=relay.server_address[1], starttls=False
        )
        dump(permit.configuration, configuration)
        thread = Thread(target=relay.serve_forever)
        thread.start()
        try:
            yield relay
        finally:
            relay.shutdown()
            thread.join(timeout=10)


def recovery_plan(permit):
    target, job = json.loads(
        child(
            permit,
            (
                "import json; from config.wsgi import application; "
                "from identities.models import User; "
                "from identities.password_models import PasswordResetDelivery; "
                "coach = User.objects.get(username='Fictitious-bank-coach', is_active=True); "
                "assert coach.has_usable_password(); "
                "coach.email = 'tec08-recovery@example.test'; coach.save(update_fields=['email']); "
                "job = PasswordResetDelivery.objects.create(email=coach.email); "
                "print(json.dumps([coach.pk, job.pk]))"
            ),
        )
    )
    plan = read_json(permit.root / "plan.json")
    plan["first"].update(target=target, password_job=job)
    return plan


def check_recheck_events(events, mode):
    def find(peer, name, **data):
        return next(
            row
            for row in events
            if row["peer"] == peer
            and row["event"] == name
            and all(row.get(key) == value for key, value in data.items())
        )

    held = find("injecteur", "lock_held", mode=mode)
    attempt = find("password", "write_attempt", atomic=True)
    rollback = find("password", "rolled_back")
    retry = find("password", "sqlite", outcome="retry_after_rollback", attempt=1)
    released = find("injecteur", "lock_released", approved=True)
    deactivate = find("precondition", "result", status=200)
    resolved = find("password", "sqlite", outcome="resolved", attempt=2)
    commit = find("password", "commit_attempt")
    ordered = [held, attempt, rollback, retry, released, deactivate, resolved]
    times = [row["monotonic"] for row in ordered]
    assert times == sorted(times)
    if mode == "reader":
        assert attempt["monotonic"] <= commit["monotonic"] <= rollback["monotonic"]
    else:
        assert rollback["monotonic"] < commit["monotonic"]
    assert retry["sqlite_code"] & 255 == sqlite3.SQLITE_BUSY
    assert not any(
        row["peer"] == "password"
        and row["event"] == "committed"
        and row["monotonic"] <= rollback["monotonic"]
        for row in events
    )
    assert sorted(row["code"] for row in events if row["event"] == "joined") == [
        0,
        0,
        0,
    ]


@pytest.mark.parametrize("mode", ["writer", "reader"])
def test_recheck_discards_recovery_of_deactivated_account(bank, mode):  # noqa: F811
    plan = recovery_plan(bank)
    case = f"password_{mode}_recheck"
    args = SimpleNamespace(case=case, backend=BACKEND, dependencies=DEPENDENCIES)
    target, job = (plan["first"][key] for key in ("target", "password_job"))
    with readonly(bank) as db:
        assert db.execute(
            "SELECT state, attempts FROM identities_passwordresetdelivery WHERE id=?",
            (job,),
        ).fetchone() == ("pending", 0)
    with recovery_relay(bank) as relay, Evidence(bank, case) as evidence:
        execute(args, bank, "d" * 40, evidence, plan)
        assert relay.accepted == 0

    assert read_json(evidence.path / "results.json")["value"] == "discarded"
    events = [
        json.loads(line)
        for line in (evidence.path / "events.jsonl").read_text("utf-8").splitlines()
    ]
    check_recheck_events(events, mode)
    with readonly(bank) as db:
        assert (
            db.execute(
                "SELECT state FROM identities_passwordresetdelivery WHERE id=?", (job,)
            ).fetchone()
            is None
        )
        assert db.execute(
            "SELECT is_active FROM identities_user WHERE id=?", (target,)
        ).fetchone() == (0,)
        assert db.execute(
            "SELECT actor_id FROM journals_activityentry "
            "WHERE target_user_id=? AND action='user_deactivated'",
            (target,),
        ).fetchall() == [(plan["actors"][0]["id"],)]
        assert db.execute(
            "SELECT state, attempts FROM notifications_emailnotification WHERE user_id=?",
            (target,),
        ).fetchall() == [("pending", 0)]
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
