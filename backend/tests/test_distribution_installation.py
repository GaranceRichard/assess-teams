"""Run distribution tests that consume the backend installation contract."""

import subprocess
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
DISTRIBUTION = BACKEND.parent / "scripts/distribution"


@pytest.mark.parametrize("suite", ["test_installation_plan.py", "test_installation_components.py"])
def test_installation_tools(suite):
    assert (DISTRIBUTION / suite).is_file()
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(DISTRIBUTION), "-p", suite, "-v"],
        cwd=BACKEND,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
