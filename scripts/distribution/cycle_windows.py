"""Local Windows Task Scheduler and Caddy control endpoints."""

import json
import os
import subprocess
from pathlib import Path


class CycleError(Exception):
    pass


class Scheduler:
    def __init__(self, state):
        self.state = state
        self.shell = (
            Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        )

    def call(self, action, component=None, *, next_plan=None):
        command = [
            str(self.shell),
            "-NoProfile",
            *(["-NonInteractive"] if action not in {"rebind", "register"} else []),
            "-File",
            str(Path(__file__).with_name("cycle_scheduler.ps1")),
            "-Action",
            action,
            "-PlanFile",
            str(self.state / "cycle.json"),
        ]
        if component:
            command += ["-Component", component]
        try:
            if action == "rebind":
                subprocess.run([*command, "-NextPlan", str(next_plan)], check=True)
                return None
            if action == "register":
                subprocess.run(command, check=True)
                return None
            result = subprocess.run(command, capture_output=True, timeout=30, check=True)
            if action in {"snapshot", "ports"}:
                return json.loads(result.stdout)
        except (OSError, ValueError, subprocess.SubprocessError):
            raise CycleError("scheduler-" + action) from None


def close_frontend(executable, address):
    # Caddy supplies AF_UNIX on Windows, including when Python omits it.
    try:
        result = subprocess.run(
            [executable, "stop", "--address", address],
            capture_output=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0
