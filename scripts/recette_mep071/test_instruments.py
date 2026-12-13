"""Targeted verification of receipt, clone guards and measurement contracts."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from bundle import DOCUMENTS, LEGAL, MODULES, inventory, verify
from campaign import BACKUP_AT, DRAIN, MEASURE, WARMUP
from inputs import Refusal, digest, load_permit, under
from metrics import percentiles, summary
from workload import requests


def dump(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def test_bundle_refuses_altered_or_extra_file(tmp_path):
    paths = {name: tmp_path / name for name in MODULES + DOCUMENTS + LEGAL}
    for path in paths.values():
        path.write_text(path.name, encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    dump(
        manifest,
        inventory("d" * 40, {name: path.read_bytes() for name, path in paths.items()}),
    )
    expected = digest(manifest)
    assert verify(tmp_path, expected) == "d" * 40
    paths["run.py"].write_text("changed", encoding="utf-8")
    with pytest.raises(Refusal, match="BUNDLE_FILE_SHA256"):
        verify(tmp_path, expected)
    (tmp_path / "unknown.py").touch()
    with pytest.raises(Refusal, match="UNEXPECTED_BUNDLE_FILE"):
        verify(tmp_path, expected)


def test_permit_prevents_creation_or_out_of_root_selection(tmp_path):
    database = tmp_path / "copy.sqlite3"
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("CREATE TABLE fixture (id INTEGER PRIMARY KEY)")
    marker = tmp_path / "permit.json"
    permit = {
        "version": 1,
        "purpose": "closed-copy",
        "campaign": "test",
        "authorization": "bank",
        "candidate": "d" * 40,
        "database": database.name,
        "organizations": [1],
    }
    dump(marker, permit)
    accepted = load_permit(marker, digest(marker))
    assert accepted.database == database
    with pytest.raises(Refusal, match="PERMIT_SHA256"):
        load_permit(marker, "0" * 64)
    dump(marker, dict(permit, database="not-created.sqlite3"))
    with pytest.raises(Refusal, match="DATABASE_MISSING"):
        load_permit(marker, digest(marker))
    assert not (tmp_path / "not-created.sqlite3").exists()
    with pytest.raises(Refusal, match="PATH_OUTSIDE_CLONE"):
        under(tmp_path, Path("../outside"))


def test_canonical_cycle_and_result_issue_statistics():
    assert (WARMUP, MEASURE, DRAIN, BACKUP_AT) == (60, 300, 60, 60)
    calls = requests({"run": 12, "question": 3, "family": 4, "results_version": 2}, 0)
    assert [call[1] for call in calls] == ["GET", "GET", "GET", "GET", "PUT"]
    assert calls[-1][2:] == ("/api/evaluations/12/responses/3/", 204, {"score": 0})
    assert percentiles(range(1, 21)) == {
        "n": 20,
        "p50_ms": 10,
        "p95_ms": 19,
        "max_ms": 20,
    }
    assert percentiles([])["p95_ms"] is None
    events = [
        {
            "phase": "warmup",
            "kind": "score",
            "outcome": "success",
            "elapsed_ms": 3,
            "finished": 1,
        },
        {
            "phase": "measure",
            "kind": "score",
            "outcome": "success",
            "elapsed_ms": 22,
            "finished": 5,
        },
        {
            "phase": "measure",
            "kind": "score",
            "outcome": "busy",
            "elapsed_ms": 2,
            "finished": 6,
        },
    ]
    results = summary(events, 5, 5)
    assert results["mutations"] == 1
    assert results["completed_after_window"] == 2
    assert results["calls_per_second"] == 0.4
    assert [row["p95_ms"] for row in results["latencies"]] == [2, 22]
