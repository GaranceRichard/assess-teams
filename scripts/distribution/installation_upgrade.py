"""Advance an authorized REF-WIN-01 release under the instance operation lock."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from cycle_controller import Controller
from cycle_plan import read_plan, validate_installation
from cycle_windows import CycleError, Scheduler
from installation_cycle import MAINTENANCE_FILE, digest, operation_lock
from installation_database import initialize_database
from installation_diagnostic import DiagnosticParser, diagnose_prepared, new_report
from installation_plan import overlaps
from installation_release import check_release, reject_link
from upgrade_assets import activate_assets, prepare_assets
from upgrade_backup import capture, verify
from upgrade_release import identity_for, next_cycle, stage_release, verify_control

REFUSALS = {
    "package": "package-incompatible-or-unverified",
    "backup": "backup-creation-refused",
    "backup-verification": "backup-invalid",
    "migration-compatibility": "migration-incompatible",
    "migration": "migration-failed",
}


def event(report, step, journal=None, **details):
    report["stage"] = step
    if journal:
        record = {"at": datetime.now(UTC).isoformat(), "stage": step, **details}
        with journal.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record) + "\n")
            stream.flush()
            os.fsync(stream.fileno())


def migrate(release, python, configuration, database, *, snapshot=None):
    initialize_database(
        release / "package/backend",
        release / "site-packages",
        configuration,
        database,
        python,
        snapshot,
        mode="upgrade-plan" if snapshot else "upgrade",
    )


def apply(args, report, old, new, document, previous, release, configuration, assets):
    state = args.state
    marker = state / MAINTENANCE_FILE
    scheduler = Scheduler(state)
    controller = Controller(state, old, scheduler, args.wait, args.ca_file)
    paths, database = document["paths"], document["sqlite"]["file"]
    python = paths["runtime"] / "python.exe"
    with marker.open("x", encoding="utf-8"):
        pass
    details = {"from": old["identity"], "to": new["identity"]}
    event(report, "stop", marker, **details)
    controller.stop(report)

    event(report, "backup", marker)
    initial_database = digest(database)
    backup = capture(previous, python, configuration, state, args.required_file)
    report["backup"] = backup
    event(report, "backup-verification", marker, backup=backup)
    snapshot = verify(previous, python, configuration, paths["backups"], backup)
    event(report, "migration-compatibility", marker)
    check_release(release, new["identity"])
    migrate(release, python, configuration, database, snapshot=snapshot)
    verify_control(state, old)
    if controller.status(report) != "stopped" or digest(database) != initial_database:
        raise CycleError("instance-changed-after-backup")

    event(report, "migration", marker)
    migrate(release, python, configuration, database)
    event(report, "assets", marker)
    activate_assets(assets)
    verify_control(state, old)
    event(report, "scheduler", marker)
    next_file = state / "cycle.upgrade.json"
    with next_file.open("x", encoding="utf-8") as stream:
        json.dump(new, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    scheduler.call("rebind", next_plan=next_file)
    next_file.replace(state / "cycle.json")
    controller = Controller(state, new, scheduler, args.wait, args.ca_file)
    event(report, "startup", marker)
    status = controller.start(
        lambda: diagnose_prepared(
            new_report("upgrade-start"), configuration, document, new["identity"], args.ca_file
        ),
        report,
    )
    if status != "running":
        raise CycleError("startup-not-running")
    try:
        event(report, "completed", marker, **details)
        marker.rename(state / f"upgrade-{uuid4().hex}.jsonl")
    except (OSError, KeyboardInterrupt):
        report["stage"] = "finalize"
        report["cleanup"] = controller.stop(report)
        raise
    report["status"] = "updated"


def upgrade(args, report):
    state = args.state
    for name in (MAINTENANCE_FILE, "cycle.upgrade.json"):
        path = state / name
        reject_link(path)
        if path.exists():
            raise CycleError("upgrade-maintenance")
    reject_link(state / "cycle.json")
    old = read_plan(state)
    configuration = verify_control(state, old)
    event(report, "package")
    identity = identity_for(args, old["identity"])
    event(report, "source-installation")
    document, previous = validate_installation(
        configuration, old["identity"], args.runtime_admission
    )
    preserved = [configuration, *(path.resolve() for path in args.required_file)]
    if any(
        overlaps(path, document["paths"][key])
        for path in preserved
        for key in ("frontend", "static")
    ):
        raise CycleError("asset-configuration-overlap")
    report.update({"from": old["identity"], "to": identity})
    event(report, "package")
    release = stage_release(args, document, previous, identity, lambda step: event(report, step))
    new = next_cycle(document, configuration, release, identity, state, old)
    event(report, "prepare-assets")
    with TemporaryDirectory(dir=state, prefix="mep-026-", ignore_cleanup_errors=True) as directory:
        assets = prepare_assets(
            previous,
            release,
            document["paths"]["runtime"] / "python.exe",
            configuration,
            document,
            Path(directory),
        )
        verify_control(state, old)
        apply(args, report, old, new, document, previous, release, configuration, assets)


def main():
    parser = DiagnosticParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--from-manifest-sha256", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--runtime-admission", type=Path, required=True)
    parser.add_argument("--ca-file", type=Path)
    parser.add_argument("--wait", type=int, default=120)
    parser.add_argument("--maintenance-confirmed", action="store_true")
    parser.add_argument("--private-storage-confirmed", action="store_true")
    parser.add_argument("--required-file", type=Path, action="append", default=[])
    args = parser.parse_args()
    report = {"status": "failed", "stage": "preflight", "targetQualification": "pending"}
    try:
        if (
            not args.state.is_absolute()
            or args.wait < 1
            or any(not path.is_absolute() for path in args.required_file)
        ):
            raise CycleError("arguments")
        if not args.maintenance_confirmed or not args.private_storage_confirmed:
            raise CycleError("maintenance-and-private-storage-required")
        with operation_lock(args.state):
            upgrade(args, report)
    except CycleError as error:
        report["reason"] = str(error)
    except (Exception, KeyboardInterrupt):
        report["reason"] = REFUSALS.get(report["stage"], "upgrade-step-refused")
    print(json.dumps(report, indent=2))
    return int(report["status"] != "updated")


if __name__ == "__main__":
    raise SystemExit(main())
