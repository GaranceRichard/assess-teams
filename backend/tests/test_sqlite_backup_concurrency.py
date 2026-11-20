"""CA01/CA04: transactional cuts while two independent processes write real tables."""

import subprocess
import sys
from pathlib import Path

import pytest

from tests import sqlite_backup_helpers

backup_instance = sqlite_backup_helpers.backup_instance
pytestmark = [pytest.mark.functional, pytest.mark.integration]


@pytest.mark.parametrize("journal", ["DELETE", "WAL"])
@pytest.mark.parametrize("repeat", range(3))
def test_backup_has_whole_concurrent_transactions(backup_instance, journal, repeat):
    config, source, _ = backup_instance
    # Read both pipes until EOF so POSIX helpers finish before coverage collection.
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "tests.sqlite_backup_process",
            str(config),
            str(source),
            journal,
            str(repeat),
        ],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        timeout=75,
    )
    assert result.returncode == 0, result.stdout + result.stderr
