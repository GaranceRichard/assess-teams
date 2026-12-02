"""Exercise the planning and notification protections together on SQLite files."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = [pytest.mark.integration, pytest.mark.functional]


@pytest.mark.parametrize(
    "case", ["mixed", "archive_first", "generation_first", "rollback", "accepted", "uncertain"]
)
def test_joint_archive_protection(case, tmp_path):
    process = subprocess.run(
        [sys.executable, "-m", "tests.test_c05_joint", case, str(tmp_path / "c05.sqlite3")],
        cwd=Path(__file__).resolve().parents[1],
        env={**os.environ, "DJANGO_SETTINGS_MODULE": "config.settings_development"},
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )
    assert process.returncode == 0, process.stdout + process.stderr
    assert f"C05 PASS {case}" in process.stdout


def run_case(case, database):
    from django.core.management import call_command
    from django.db import connection, connections

    from tests.sqlite_contention_process import configure

    configure(database)
    from tests.c05_joint_mixed import mixed_workers
    from tests.c05_joint_races import race

    try:
        call_command("migrate", verbosity=0)
        if case == "mixed":
            mixed_workers()
        else:
            race(case)
        with connection.cursor() as cursor:
            assert cursor.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            assert cursor.execute("PRAGMA foreign_key_check").fetchall() == []
    finally:
        connections.close_all()
    print(f"C05 PASS {case}", flush=True)


if __name__ == "__main__":
    run_case(*sys.argv[1:])
