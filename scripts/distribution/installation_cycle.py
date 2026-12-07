"""Prepare and operate an installed REF-WIN-01 instance locally."""

import argparse
import hashlib
import json
import os
import re
import sys
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from cycle_controller import Controller
from cycle_plan import check_timezone, make_plan, read_plan, validate_installation
from cycle_windows import CycleError, Scheduler
from installation_diagnostic import DiagnosticParser, diagnose_prepared, new_report
from installation_release import reject_link


MAINTENANCE_FILE = "upgrade.pending"


@contextmanager
def operation_lock(state):
    if os.name != "nt":
        raise CycleError("windows-required")
    import msvcrt

    lock = state / "operation.lock"
    reject_link(state)
    reject_link(lock)
    with lock.open("a+b") as stream:
        stream.seek(0)
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise CycleError("operation-in-progress") from None
        try:
            yield
        finally:
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def prepare(args):
    if not re.fullmatch(r"[a-f0-9]{40}", args.source) or not all(
        re.fullmatch(r"[a-f0-9]{64}", value)
        for value in (args.manifest_sha256, args.runtime_admission_sha256)
    ):
        raise CycleError("release-identity")
    state = args.state
    frontend = state / "frontend"
    config_file = frontend / "caddy.json"
    plan_file = state / "cycle.json"
    for path in (frontend, config_file, plan_file):
        reject_link(path)
    if not frontend.is_dir() or plan_file.exists():
        raise CycleError("control-directories")
    identity = {
        "sourceCommit": args.source,
        "manifestSha256": args.manifest_sha256,
        "runtimeAdmissionSha256": args.runtime_admission_sha256,
    }
    configuration = args.configuration.resolve(strict=True)
    configuration_hash = digest(configuration)
    document, release = validate_installation(configuration, identity, args.runtime_admission)
    plan, caddy = make_plan(
        document, configuration, release, identity, state, args.frontend_account, datetime.now(UTC)
    )
    if digest(configuration) != configuration_hash:
        raise CycleError("configuration-changed")
    plan["configurationSha256"] = configuration_hash
    with config_file.open("x", encoding="utf-8") as stream:
        json.dump(caddy, stream, indent=2)
    try:
        plan["frontendSha256"] = digest(config_file)
        with plan_file.open("x", encoding="utf-8") as stream:
            json.dump(plan, stream, indent=2)
    except (Exception, KeyboardInterrupt):
        config_file.unlink()
        plan_file.unlink(missing_ok=True)
        raise
    return "prepared"


def operate(args, report):
    if args.operation in {"prepare", "start", "restart"}:
        maintenance = args.state / MAINTENANCE_FILE
        reject_link(maintenance)
        if maintenance.exists():
            raise CycleError("upgrade-maintenance")
    if args.operation == "prepare":
        return prepare(args)
    plan = read_plan(args.state)
    control = Controller(args.state, plan, Scheduler(args.state), args.wait, args.ca_file)
    if args.operation == "status":
        return control.status(report, services_only=args.services_only)
    if args.operation == "stop":
        return control.stop(report)
    configuration = Path(plan["configuration"])
    if (
        digest(configuration) != plan["configurationSha256"]
        or digest(args.state / "frontend/caddy.json") != plan["frontendSha256"]
    ):
        raise CycleError("configuration-changed")
    document, _ = validate_installation(configuration, plan["identity"], args.runtime_admission)
    check_timezone(document["services"]["timezone"], datetime.now(UTC))

    def diagnose():
        return diagnose_prepared(
            new_report("cycle-start"),
            configuration,
            document,
            plan["identity"],
            args.ca_file,
        )

    if args.operation == "restart":
        control.stop(report)
    return control.start(diagnose, report, services_only=args.services_only)


def main():
    parser = DiagnosticParser(prog="installation_cycle.py", description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    commands = parser.add_subparsers(
        dest="operation", parser_class=argparse.ArgumentParser, required=True
    )
    prep = commands.add_parser("prepare")
    prep.add_argument("--configuration", type=Path, required=True)
    prep.add_argument("--source", required=True)
    prep.add_argument("--manifest-sha256", required=True)
    prep.add_argument("--runtime-admission", type=Path, required=True)
    prep.add_argument("--runtime-admission-sha256", required=True)
    prep.add_argument("--frontend-account", required=True)
    for name in ("start", "status", "stop", "restart"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--wait", type=int, default=120)
        cmd.add_argument("--ca-file", type=Path)
        if name != "stop":
            cmd.add_argument("--services-only", action="store_true")
        if name in {"start", "restart"}:
            cmd.add_argument("--runtime-admission", type=Path, required=True)
    args = parser.parse_args()
    report = {
        "operation": args.operation,
        "status": "failed",
        "at": datetime.now(UTC).isoformat(),
        "targetQualification": "pending",
    }
    try:
        if not args.state.is_absolute() or getattr(args, "wait", 1) < 1:
            raise CycleError("arguments")
        with operation_lock(args.state):
            report["status"] = operate(args, report)
    except CycleError as error:
        report["reason"] = str(error)
    except (Exception, KeyboardInterrupt):
        report["reason"] = "preflight-or-local-operation"
    print(json.dumps(report, indent=2))
    return int(report["status"] == "failed")


if __name__ == "__main__":
    sys.exit(main())
