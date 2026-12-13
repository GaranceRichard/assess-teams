"""Launch the existing O07 command on the supported runtime for REP-REF-01."""

import os
import subprocess
import sys
import time

from http_client import utc
from inputs import Refusal, require


def start_backup(args, permit, evidence, measured):
    permit.check_database()
    entry = (
        "import sys; sys.path[:0] = sys.argv[1:3]; sys.argv = sys.argv[3:]; "
        "from tools.sqlite_backup import main; sys.exit(main())"
    )
    with (
        (evidence.path / "o07.txt").open("xb") as output,
        (evidence.path / "o07.stderr").open("xb") as error,
    ):
        process = subprocess.Popen(
            [
                sys.executable,
                "-I",
                "-S",
                "-B",
                "-c",
                entry,
                str(args.backend),
                str(args.dependencies),
                "sqlite_backup",
                "create",
                "--config",
                str(permit.configuration),
                "--private-storage-confirmed",
                "--inventory-confirmed",
                "--progress",
            ],
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=error,
        )
    evidence.event(
        {
            "event": "o07_started",
            "at_utc": utc(),
            "pid": process.pid,
            "offset_seconds": time.monotonic() - measured,
        }
    )
    return process


def finish_backup(process, evidence, *, deadline=None):
    if not process:
        return
    code = process.poll()
    if code is None:
        evidence.event({"event": "o07_still_active", "at_utc": utc()})
        try:
            code = process.wait(
                timeout=max(0, deadline - time.monotonic()) if deadline else 0
            )
        except subprocess.TimeoutExpired:
            system = os.path.join(os.environ["SystemRoot"], "System32", "taskkill.exe")
            subprocess.run(
                [system, "/PID", str(process.pid), "/T", "/F"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=10,
                check=False,
            )
            process.wait(timeout=5)
            raise Refusal("O07_INCOMPLETE") from None
    evidence.event({"event": "o07_completed", "at_utc": utc(), "code": code})
    require(code == 0, "O07_REFUSED")
