import sqlite3
from contextlib import closing

import pytest

from tests.sqlite_probe_helpers import measure_in_process

pytestmark = [pytest.mark.integration, pytest.mark.functional]


@pytest.mark.parametrize("journal", ["DELETE", "WAL"])
@pytest.mark.parametrize("scenario", ["writer_waits", "writer_times_out", "read_during_write"])
def test_separate_processes_wait_read_or_refuse_without_partial_writes(tmp_path, journal, scenario):
    result = measure_in_process(
        "probe",
        tmp_path / "probe.sqlite3",
        journal=journal,
        timeout=0.1,
        scenario=scenario,
    )
    if scenario == "writer_times_out":
        assert result["outcome"] == "locked"
        assert result["code"] == "SQLITE_BUSY"
        assert 0.08 <= result["seconds"] < 5
        assert result["value"] == result["audit"] == 0
    else:
        assert result["outcome"] == "ok"
        assert result["value"] == result["audit"] == (2 if scenario == "writer_waits" else 0)
    assert result["integrity"] == "ok"


@pytest.mark.parametrize("journal", ["DELETE", "WAL"])
def test_writer_handoff_remains_atomic_when_the_holder_is_descheduled(tmp_path, journal):
    path = tmp_path / "probe.sqlite3"
    result = measure_in_process(
        "probe", path, pause_holder=True, journal=journal, timeout=0.1, scenario="writer_waits"
    )
    assert result["outcome"] == "ok"
    assert result["code"] is None
    assert result["value"] == result["audit"] == 2
    assert result["integrity"] == "ok"
    with closing(sqlite3.connect(path)) as connection:
        assert connection.execute("SELECT value FROM audit ORDER BY rowid").fetchall() == [
            (1,),
            (2,),
        ]


@pytest.mark.parametrize("journal, outcome", [("DELETE", "locked"), ("WAL", "ok")])
def test_reader_snapshot_blocks_delete_commit_but_not_wal(tmp_path, journal, outcome):
    result = measure_in_process(
        "probe",
        tmp_path / "probe.sqlite3",
        journal=journal,
        timeout=0.1,
        scenario="reader_blocks_commit",
    )
    assert result["outcome"] == outcome
    assert result["value"] == result["audit"] == (1 if outcome == "ok" else 0)
    assert result["integrity"] == "ok"


@pytest.mark.parametrize("reopen", [False, True])
def test_write_first_processes_preserve_counter_and_audit_with_connection_policy(tmp_path, reopen):
    result = measure_in_process(
        "load",
        tmp_path / "load.sqlite3",
        journal="DELETE",
        timeout=5,
        count=5,
        hold=0.005,
        reopen=reopen,
    )
    assert result["success"] == 10
    assert result["errors"] == 0
    assert result["integrity"] == "ok"
