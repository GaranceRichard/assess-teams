"""Counterexamples for the two TEC-09 barriers and their effect oracles."""

from copy import deepcopy
from unittest.mock import Mock

import pytest
import tec09
from inputs import Refusal, read_json, require
from metrics import Evidence
from scenarios import execute
from tec09_effects import completion, copy_delta, durable, precondition
from test_bank_extras import child
from test_peers import BACKEND, DEPENDENCIES, bank  # noqa: F401


def trace(events):
    def event(peer, timeout, expected):
        name, facts = next(records)
        require(name == expected, "ORDER_MISMATCH")
        return dict(event=name, pid=peer.process.pid, **facts)

    records = iter(events)
    return Mock(event=event)


@pytest.mark.parametrize(
    "second",
    [
        ("write_attempt", {"kind": "completion"}),
        ("run_read", {"run": 9, "actor": 2}),
        ("run_read", {"run": 3, "actor": 1}),
        ("run_read", {"run": 3, "actor": 2, "missing": True}),
    ],
)
def test_no_writer_released_on_missing_or_wrong_read(monkeypatch, second):
    first = {
        "run": 3,
        "actor": 1,
        "state": "in_progress",
        "has_notes": True,
        "missing": False,
    }
    pool = trace([("run_read", first), (second[0], {**first, **second[1]})])
    peers = [Mock(), Mock()]
    monkeypatch.setattr(tec09, "app", Mock(side_effect=peers))
    plan = {"first": {"run": 3}, "actors": [{"id": 1}, {"id": 2}]}
    with pytest.raises(Refusal):
        tec09.double_finalize(pool, Mock(), None, plan, {})
    for peer in peers:
        peer.channel.send.assert_called_once_with("go")


@pytest.mark.parametrize("phase", ["commit", "completion"])
def test_busy_attribution_and_rollback(phase):
    events = [
        ("busy", {"phase": phase, "code": 5}),
        ("rolled_back", {}),
        (
            "sqlite",
            {
                "operation": "http",
                "outcome": "non_replayable",
                "attempt": 1,
                "sqlite_code": 5,
                "correlation_id": "a",
            },
        ),
        ("result", {"status": 500, "busy": True, "correlation": "a"}),
    ]
    assert tec09.refused(trace(events), Mock(), phase)["status"] == 500
    for invalid in (
        events[1:],
        events[:1] + events[2:],
        [events[1], events[0]],
        [("busy", {"phase": "counter", "code": 5})],
        [("busy", {"phase": phase, "code": 6})],
        events[:-1] + [("result", {"status": 500, "busy": True, "correlation": "b"})],
    ):
        with pytest.raises(Refusal):
            tec09.refused(trace(invalid), Mock(), phase)


def test_rollback_requires_complete_copy_and_journal():
    version = {"id": 1, "family_id": 2, "organization_id": 3, "name": "hash"}
    question = {
        "id": 1,
        "evaluation_id": 1,
        "name": "hash",
        "index": 1,
        "lineage_id": 1,
        "appreciation_markers": "hash",
    }
    old = {
        "versions": [version],
        "families": [{"id": 2, "next_version": 3}],
        "questions": [question],
        "journal": [],
    }
    pending = {
        "versions": [version, dict(version, id=5, version=3, status="DRAFT")],
        "questions": [question, dict(question, id=2, evaluation_id=5)],
        "families": [{"id": 2, "next_version": 4}],
        "journal": [
            {
                "actor_id": 7,
                "action": "evaluation_version_created",
                "organization_origin_id": 3,
                "team_id": None,
            }
        ],
    }
    copy_delta(old, pending, 1, 7)
    for table, rows in pending.items():
        with pytest.raises(Refusal):
            copy_delta(old, {**pending, table: old[table]}, 1, 7)
        with pytest.raises(Refusal):
            durable(
                {"queues": {}},
                {"ok": True, "state": {**old, table: rows}, "queues": {}},
                old,
            )


def test_only_winner_can_complete_without_other_effects():
    run = {
        "id": 3,
        "organization_id": 1,
        "team_id": 4,
        "state": "in_progress",
        "completed_by_id": None,
        "completed_at": None,
        "assignee_id": 1,
    }
    before = {"runs": [run], "notes": [{"run_id": 3, "score": 5}], "journal": []}
    plan = {"first": {"run": 3}, "actors": [{"id": 1}, {"id": 2}]}
    precondition("double_finalize", plan, before)
    pending = {
        "runs": [
            dict(
                run,
                state="completed",
                completed_by_id=1,
                completed_at="now",
                completed_by_name="hash",
            )
        ],
        "journal": [
            {
                "actor_id": 1,
                "action": "evaluation_completed",
                "team_id": 4,
                "organization_origin_id": 1,
            }
        ],
    }
    expected = completion(before, pending, 3, 1)
    with pytest.raises(Refusal):
        completion(before, pending, 3, 2)
    with pytest.raises(Refusal):
        precondition(
            "double_finalize", plan, dict(before, notes=[{"run_id": 3, "score": None}])
        )
    after = {"ok": True, "state": deepcopy(expected), "queues": {}}
    durable({"queues": {}}, after, expected)
    after["state"]["notes"][0]["score"] = 9
    with pytest.raises(Refusal):
        durable({"queues": {}}, after, expected)
    with pytest.raises(Refusal):
        durable(
            {"queues": {}}, dict(after, state=expected, queues={"mail": 1}), expected
        )


def test_coach_and_admin_keep_provenance_across_roles(bank):  # noqa: F811
    plan = read_json(bank.root / "plan.json")
    coach = read_json(bank.root / "charge.json")["clients"][0]
    plan["actors"].insert(
        0, {"id": coach["actor"], "credentials": coach["credentials"]}
    )
    child(
        bank,
        "from config.wsgi import application; "
        "from assessments.models import EvaluationRun; "
        f"EvaluationRun.objects.get(pk={coach['run']}).questions.filter(index=2).update(score=7)",
    )
    args = Mock(case="double_finalize", backend=BACKEND, dependencies=DEPENDENCIES)
    with Evidence(bank, "final") as evidence:
        execute(args, bank, "d" * 40, evidence, plan)
    winner, loser, first, second = read_json(evidence.path / "results.json")
    assert loser["busy"] and winner["completion_sha256"] == first["completion_sha256"]
    assert first["completion_sha256"] != second["completion_sha256"]
    assert first["provenance_sha256"] == second["provenance_sha256"]
