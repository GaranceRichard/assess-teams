"""Launch the existing O07 command on the supported runtime for REP-REF-01."""

import json
import os
import re
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from http_client import utc
from inputs import Refusal, digest, local_volume, read_json, require, under
from inspect_db import report


def run_backup(markers):
    from tools import sqlite_backup, sqlite_backup_bundle

    original = sqlite_backup_bundle.online_backup
    with Path(markers).open("x", encoding="utf-8") as stream:

        def mark(event):
            stream.write(
                json.dumps(
                    {"event": event, "monotonic": time.monotonic(), "utc": utc()}
                )
                + "\n"
            )
            stream.flush()

        def observe_copy(*args, **kwargs):
            mark("copy_started")
            elapsed = original(*args, **kwargs)
            mark("copy_finished")
            return elapsed

        with patch.object(sqlite_backup_bundle, "online_backup", observe_copy):
            return sqlite_backup.main()


def start_backup(args, permit, evidence, measured):
    permit.check_database()
    entry = (
        "import sys; sys.path[:0] = sys.argv[1:4]; markers = sys.argv[4]; "
        "sys.argv = sys.argv[5:]; from backup_handoff import run_backup; "
        "sys.exit(run_backup(markers))"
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
                str(Path(__file__).resolve().parent),
                str(evidence.path / "o07-copy.jsonl"),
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


def read_capture(permit, evidence, backend, calls):
    receipt = (evidence.path / "o07.txt").read_text(encoding="utf-8").strip()
    match = re.fullmatch(
        r"VERIFIED ([a-f0-9-]{36}) manifest_sha256=([a-f0-9]{64}) restore_qualified=false",
        receipt,
    )
    require(match is not None, "O07_RECEIPT")
    identifier, expected_manifest = match.groups()
    configured = read_json(permit.configuration)["paths"]["backups"]
    backups = (permit.configuration.parent / configured).resolve()
    bundle = under(backups, identifier)
    manifest_file = under(bundle, "manifest.json")
    require(digest(manifest_file) == expected_manifest, "O07_MANIFEST_SHA256")
    manifest = read_json(manifest_file)
    require(manifest["backup_id"] == identifier, "O07_BACKUP_ID")
    database = under(bundle, "database.sqlite3")
    local_volume(database)
    checksum = manifest["database_sha256"]
    require(digest(database) == checksum, "O07_DATABASE_SHA256")
    markers = [
        json.loads(line)
        for line in (evidence.path / "o07-copy.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]
    require(
        [row["event"] for row in markers] == ["copy_started", "copy_finished"]
        and markers[0]["monotonic"] <= markers[1]["monotonic"],
        "O07_COPY_MARKERS",
    )
    state = database.stat()
    captured = report(
        replace(permit, database=database, file_identity=(state.st_dev, state.st_ino)),
        backend,
        ids=[
            row["correlation"].replace("-", "")
            for row in calls
            if row.get("correlation") and row["kind"] == "score"
        ],
    )
    require(captured["ok"] and digest(database) == checksum, "O07_COPY_INTEGRITY")
    return {
        "backup_id": identifier,
        "manifest_sha256": expected_manifest,
        "database_sha256": checksum,
        "copy": markers,
        "inspection": captured,
    }
