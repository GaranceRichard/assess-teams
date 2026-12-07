"""Capture and independently verify O07 using the installed source release."""

import json
import re

from installation_release import reject_link
from package_common import require
from upgrade_release import run_installed

# Older MEP-064 releases launch their schema reference with -m and implicit
# imports. Embedded CPython needs the same explicit import roots as O07.
REFERENCE = """
import json
import subprocess
from functools import cache
from tools import sqlite_backup_schema

@cache
def isolated_reference():
    entry = (
        "import sys,runpy; sys.path[:0]=sys.argv[1:3]; "
        "runpy.run_module('tools.sqlite_backup_schema', run_name='__main__')"
    )
    result = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", entry, *sys.path[:2]],
        capture_output=True, check=True, timeout=60,
    )
    return json.loads(result.stdout)

sqlite_backup_schema.trusted_reference = isolated_reference
"""

CREATE = (
    REFERENCE
    + """
import json
from pathlib import Path
from tools.sqlite_backup_bundle import create_bundle
from tools.sqlite_backup_files import digest, tree_files

release, configuration, control = map(Path, sys.argv[1:4])
extras = [*tree_files(release), control / "cycle.json", control / "frontend/caddy.json"]
extras.extend(map(Path, json.load(sys.stdin)))
root = create_bundle(configuration, confirmed=True, inventory_confirmed=True,
                     extras=extras)
print(json.dumps({"id": root.name, "manifestSha256": digest(root / "manifest.json")}))
"""
)

VERIFY = (
    REFERENCE
    + """
from tools.sqlite_backup_bundle import verify_bundle
verify_bundle(*sys.argv[1:3], confirmed=True)
"""
)


def capture(previous, python, configuration, state, extras):
    report = json.loads(
        run_installed(
            previous,
            python,
            configuration,
            CREATE,
            previous,
            configuration,
            state,
            input_text=json.dumps([str(path) for path in extras]),
        )
    )
    require(
        re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", report["id"])
        and re.fullmatch(r"[0-9a-f]{64}", report["manifestSha256"]),
        "backup-receipt",
    )
    return report


def verify(previous, python, configuration, backups, receipt):
    root = backups / receipt["id"]
    reject_link(root)
    run_installed(previous, python, configuration, VERIFY, root, receipt["manifestSha256"])
    return root / "database.sqlite3"
