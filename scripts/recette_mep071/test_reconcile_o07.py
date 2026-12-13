"""Correlate SQLite observations with the ledger without inventing a commit."""

import sqlite3
import time
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace

import pytest
from backup_handoff import finish_backup, read_capture, start_backup
from inputs import Refusal, digest, read_json
from inspect_db import report
from metrics import Evidence
from reconcile_o07 import reconcile_capture
from test_instruments import dump
from test_peers import BACKEND, DEPENDENCIES, bank  # noqa: F401

LANES = [{"alias": "a", "actor": 2, "run": 3, "question": 4}]
CORRELATION = "00000000-0000-0000-0000-000000000001"


def state(value, *, logged=False):
    return {
        "ok": True,
        "state": {"notes": [{"run_id": 3, "source_question_id": 4, "score": value}]},
        "http_logs": [(CORRELATION.replace("-", ""), 204, "PUT", 2, 5, 6)]
        if logged
        else [],
    }


def write(cycle, started, finished, *, status=204, score=9, outcome="success"):
    return {
        "client": "a",
        "cycle": cycle,
        "kind": "score",
        "score": score,
        "monotonic": started,
        "finished": finished,
        "status": status,
        "outcome": outcome,
        "correlation": CORRELATION if cycle == 1 else None,
    }


def copy(value, *, logged=False):
    return {
        "inspection": state(value, logged=logged),
        "copy": [
            {"event": "copy_started", "monotonic": 10},
            {"event": "copy_finished", "monotonic": 20},
        ],
        "manifest_sha256": "a" * 64,
    }


def test_a_response_alone_cannot_place_the_commit():
    report = reconcile_capture(state(5), state(9), copy(9), LANES, [write(1, 1, 3)])
    event = report["writes"][0]
    assert event["position"] == "response_before_copy"
    assert event["observation"] == "individual_commit_unresolved"
    assert event["exact_commit_position"] == "undetermined"


def test_durable_capture_and_persisted_log_can_corroborate_a_write():
    report = reconcile_capture(
        state(5),
        state(0),
        copy(9, logged=True),
        LANES,
        [write(1, 9, 12), write(2, 21, 28, score=0)],
    )
    first, later = report["writes"]
    assert first["observation"] == "durable_state_and_http_log_correlate"
    assert first["exact_commit_position"] == "undetermined"
    assert first["durable_notes"] == {"baseline": 5, "capture": 9, "after": 0}
    assert later["observation"] == "cannot_be_in_copy"


def test_repeated_or_unanswered_writes_preserve_uncertainty():
    events = [write(1, 5, 8), write(2, 9, 21, status=None, outcome="undetermined")]
    report = reconcile_capture(state(5), state(9), copy(9, logged=True), LANES, events)
    first, last = report["writes"]
    assert first["compatible_attempts"] == last["compatible_attempts"] == 2
    assert [entry["observation"] for entry in report["writes"]] == [
        "individual_commit_unresolved",
        "individual_commit_unresolved",
    ]
    assert last["position"] == "overlap_or_server_finish_unknown"
    missing = reconcile_capture(
        state(5), None, None, LANES, events, missing_reason="O07_REFUSED"
    )
    assert missing["capture_unavailable_reason"] == "O07_REFUSED"
    assert missing["writes"][1]["exact_commit_position"] == "undetermined"


def commit_fixture_note(permit, lane, score):
    with closing(sqlite3.connect(permit.database)) as connection:
        connection.execute(
            "UPDATE assessments_evaluationrunquestion SET score=? "
            "WHERE run_id=? AND source_question_id=?",
            (score, lane["run"], lane["question"]),
        )
        connection.commit()


def test_rep_ref_handoff_reuses_o07_closed_files(bank):  # noqa: F811
    document = read_json(bank.configuration)
    for value in document["paths"].values():
        Path(value).mkdir(parents=True, exist_ok=True)
    for key in ("frontend", "static", "runtime"):
        (Path(document["paths"][key]) / "index.html").write_text(
            "Bank asset", encoding="utf-8"
        )
    for key in ("certificate_file", "private_key_file"):
        path = bank.root / f"bank-{key}.txt"
        path.write_text("Fictitious bench input", encoding="utf-8")
        document["http"][key] = str(path)
    dump(bank.configuration, document)
    args = SimpleNamespace(backend=BACKEND, dependencies=DEPENDENCIES)
    lane = read_json(bank.root / "charge.json")["clients"][0]
    before = report(bank, BACKEND)
    first_start = time.monotonic()
    commit_fixture_note(bank, lane, 9)
    writes = [
        dict(
            write(1, first_start, time.monotonic()),
            client=lane["alias"],
            correlation=None,
        )
    ]
    with Evidence(bank, "o07") as evidence:
        process = start_backup(args, bank, evidence, time.monotonic() - 60)
        try:
            assert process.wait(timeout=120) == 0, (
                evidence.path / "o07.stderr"
            ).read_bytes()
        finally:
            finish_backup(process, evidence)

    second_start = time.monotonic()
    commit_fixture_note(bank, lane, 0)
    writes.append(
        dict(write(2, second_start, time.monotonic(), score=0), client=lane["alias"])
    )
    capture = read_capture(bank, evidence, BACKEND, writes)
    observed = reconcile_capture(before, report(bank, BACKEND), capture, [lane], writes)
    first, second = observed["writes"]
    assert first["durable_notes"] == {"baseline": 5, "capture": 9, "after": 0}
    assert first["position"] == "response_before_copy"
    assert first["observation"] == "individual_commit_unresolved"
    assert second["observation"] == "cannot_be_in_copy"
    assert (evidence.path / "o07.txt").read_text().startswith("VERIFIED ")
    backups = list(Path(document["paths"]["backups"]).glob("*/manifest.json"))
    assert (
        len(backups) == 1
        and digest(backups[0]) in (evidence.path / "o07.txt").read_text()
    )
    copied_db = backups[0].with_name("database.sqlite3")
    with copied_db.open("ab") as stream:
        stream.write(b"unexpected byte in the bank copy")
    with pytest.raises(Refusal, match="O07_DATABASE_SHA256"):
        read_capture(bank, evidence, BACKEND, writes)
