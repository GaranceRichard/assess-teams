"""Recover an authorized upgrade point on an isolated REF-WIN-01 instance."""

import json
import re
import time
from pathlib import Path
from uuid import UUID

from cycle_windows import CycleError
from installation_diagnostic import DiagnosticParser
from rollback_operation import rollback


def main():
    parser = DiagnosticParser(description=__doc__)
    for option in ("state", "clone-state", "configuration", "runtime-admission"):
        parser.add_argument("--" + option, type=Path, required=True)
    for option in (
        "upgrade-trace",
        "upgrade-sha256",
        "point",
        "backup-sha256",
        "authorization",
        "frontend-account",
    ):
        parser.add_argument("--" + option, required=True)
    parser.add_argument("--required-file", type=Path, action="append", default=[])
    parser.add_argument("--maintenance-confirmed", action="store_true")
    parser.add_argument("--private-storage-confirmed", action="store_true")
    parser.add_argument("--ca-file", type=Path)
    parser.add_argument("--wait", type=int, default=120)
    args = parser.parse_args()
    clock = time.monotonic()
    report = {"status": "failed", "stage": "preflight", "targetQualification": "pending"}
    try:
        if (
            args.wait < 1
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", args.authorization)
            or str(UUID(args.point)) != args.point
            or not all(
                re.fullmatch(r"[0-9a-f]{64}", v) for v in (args.backup_sha256, args.upgrade_sha256)
            )
            or not all(path.is_absolute() for path in (args.runtime_admission, *args.required_file))
        ):
            raise CycleError("arguments")
        if not args.maintenance_confirmed or not args.private_storage_confirmed:
            raise CycleError("maintenance-and-private-storage-required")
        rollback(args, report, clock)
    except CycleError as error:
        report.setdefault("reason", str(error))
    except (Exception, KeyboardInterrupt):
        report.setdefault("reason", "rollback-step-refused")
    report["elapsedMilliseconds"] = round((time.monotonic() - clock) * 1000)
    print(json.dumps(report, indent=2))
    return int(report["status"] != "recovered-services-only")


if __name__ == "__main__":
    raise SystemExit(main())
