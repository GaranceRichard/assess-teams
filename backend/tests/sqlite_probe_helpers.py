"""Finish multiprocessing helpers before pytest-cov consolidates the test shard."""

import json
import subprocess
import sys
from pathlib import Path

SCRIPT = """
import json, sys
from tools.sqlite_load import load
from tools import sqlite_probe

def observe_writer_wait(channel, timeout=20):
    message = original_receive(channel, timeout)
    if message in ("started", "writer_blocked"):
        # Keep the lock beyond the native busy timeout before acknowledging release.
        assert not channel.poll(0.3), "Writer completed while the original lock was held"
        assert message == "writer_blocked", "Writer did not confirm SQLite contention"
    return message

if __name__ == '__main__':
    operation = {'probe': sqlite_probe.probe, 'load': load}[sys.argv[1]]
    if sys.argv[3:] == ["pause-holder"]:
        original_receive = sqlite_probe.receive
        sqlite_probe.receive = observe_writer_wait
    print(json.dumps(operation(**json.loads(sys.argv[2]))))
"""


def measure_in_process(operation, path, *, pause_holder=False, **parameters):
    # Capturing both pipes also waits for inherited descriptors to close in helpers.
    # In particular, POSIX's resource_tracker must exit before pytest-cov combines.
    command = [
        sys.executable,
        "-c",
        SCRIPT,
        operation,
        json.dumps({"path": str(path), **parameters}),
    ]
    if pause_holder:
        command.append("pause-holder")
    result = subprocess.run(
        command,
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout)
