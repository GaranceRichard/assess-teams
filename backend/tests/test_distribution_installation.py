"""Run distribution tests that consume the backend installation contract."""

import subprocess
import sys
from pathlib import Path

DISTRIBUTION = Path(__file__).resolve().parents[2] / "scripts/distribution"


def test_installation_plan():
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "-v", "test_installation_plan"],
        cwd=DISTRIBUTION,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
