"""Recover an authorized upgrade point on an isolated REF-WIN-01 instance."""

import time
from types import SimpleNamespace
from uuid import uuid4

from cycle_controller import Controller
from cycle_plan import read_plan
from cycle_windows import CycleError, Scheduler
from installation_cycle import MAINTENANCE_FILE, digest, operation_lock, prepare
from installation_diagnostic import (
    check_components,
    diagnose_prepared,
    new_report,
    prepared_configuration,
)
from installation_plan import verify_package
from installation_upgrade import event
from rollback_history import checked_path, ensure_isolated, previous_transition
from rollback_snapshot import recover_snapshot
from upgrade_release import verify_control


def pending(state, phase):
    marker = checked_path(state / MAINTENANCE_FILE)
    if marker.exists():
        raise CycleError(phase + "-maintenance")
    return marker


def record(report, journal, start, stage, **details):
    event(
        report,
        stage,
        journal,
        elapsedMilliseconds=round((time.monotonic() - start) * 1000),
        **details,
    )


def execute(args, report, active, source_config, source, clone, clock):
    initial = pending(args.state, "source")
    marker = pending(args.clone_state, "clone")
    if checked_path(args.state / "cycle.upgrade.json").exists():
        raise CycleError("source-maintenance")
    if checked_path(args.clone_state / "cycle.json").exists():
        raise CycleError("clone-control-already-prepared")
    previous = previous_transition(
        args.state,
        args.upgrade_trace,
        args.upgrade_sha256,
        active["identity"],
        args.point,
        args.backup_sha256,
    )
    report.update({"from": active["identity"], "to": previous})
    bundle = checked_path(source["paths"]["backups"] / args.point)
    runtime = clone["paths"]["runtime"]
    release = clone["paths"]["releases"] / previous["manifestSha256"]
    clone_configuration_sha = digest(args.configuration)
    report["stage"] = "previous-release"
    check_components(release, previous, clone["paths"])
    verify_package(
        release / "package",
        previous["manifestSha256"],
        previous["sourceCommit"],
        runtime=runtime,
        admission=(args.runtime_admission, previous["runtimeAdmissionSha256"]),
    )
    journal = args.clone_state / f"rollback-{uuid4().hex}.jsonl"
    with journal.open("x", encoding="utf-8"), marker.open("x", encoding="utf-8"):
        pass
    report["journal"] = journal.name

    def trace(stage, **details):
        record(report, journal, clock, stage, **details)

    trace(
        "snapshot",
        upgrade=args.upgrade_trace,
        upgradeSha256=args.upgrade_sha256,
        point=args.point,
        backupSha256=args.backup_sha256,
        authority=args.authorization,
        identities={"from": report["from"], "to": report["to"]},
    )
    controller = None
    try:
        report["restore"] = recover_snapshot(
            args, bundle, args.configuration, source_config, release, runtime, previous
        )
        trace("prepare-clone", restore=report["restore"])
        prepare(
            SimpleNamespace(
                state=args.clone_state,
                configuration=args.configuration,
                source=previous["sourceCommit"],
                manifest_sha256=previous["manifestSha256"],
                runtime_admission=args.runtime_admission,
                runtime_admission_sha256=previous["runtimeAdmissionSha256"],
                frontend_account=args.frontend_account,
            )
        )
        clone_plan = read_plan(args.clone_state)
        if clone_plan["configurationSha256"] != clone_configuration_sha:
            raise CycleError("clone-configuration-changed")
        scheduler = Scheduler(args.clone_state)
        scheduler.call("register")
        source_control = Controller(
            args.state, active, Scheduler(args.state), args.wait, args.ca_file
        )
        if read_plan(args.state) != active:
            raise CycleError("source-cycle-changed")
        verify_control(args.state, active)
        verify_control(args.clone_state, clone_plan)
        with initial.open("x", encoding="utf-8"):
            pass
        record(report, initial, clock, "rollback", rollbackJournal=journal.name, point=args.point)
        trace("drain-source")
        report["sourceStatus"] = source_control.stop(report)
        report["sourceComponents"] = report.get("components")
        if report["sourceStatus"] != "stopped":
            raise CycleError("source-not-stopped")

        trace("verify-clone")
        if digest(clone["sqlite"]["file"]) != report["restore"]["database_sha256"]:
            raise CycleError("restored-database-changed")
        verify_control(args.clone_state, clone_plan)

        trace("start-clone")
        controller = Controller(args.clone_state, clone_plan, scheduler, args.wait, args.ca_file)
        report["cloneStatus"] = controller.start(
            lambda: diagnose_prepared(
                new_report("rollback-start"), args.configuration, clone, previous, args.ca_file
            ),
            report,
            services_only=True,
        )
        if report["cloneStatus"] != "running-with-workers-suspended":
            raise CycleError("clone-not-running-safely")
        trace("completed", diagnostic=report["diagnostic"], components=report["components"])
        report["status"] = "recovered-services-only"
    except (Exception, KeyboardInterrupt) as error:
        failed_stage = report["stage"]
        if controller is not None and report.get("cleanup") != "stopped":
            try:
                report["cleanup"] = controller.stop(report)
            except (Exception, KeyboardInterrupt):
                report["cleanup"] = "incomplete"
        report["reason"] = str(error) if isinstance(error, CycleError) else "rollback-step-refused"
        try:
            trace(
                "failed",
                failureStage=failed_stage,
                reason=report["reason"],
                observation={k: v for k, v in report.items() if k not in {"stage", "status"}},
            )
        finally:
            report["stage"] = failed_stage
        raise


def rollback(args, report, clock):
    checked_path(args.state)
    checked_path(args.clone_state)
    checked_path(args.configuration)
    with operation_lock(args.state):
        pending(args.state, "source")
        checked_path(args.state / "cycle.json")
        active = read_plan(args.state)
        source_config = checked_path(verify_control(args.state, active))
        source = prepared_configuration(source_config)
        clone = prepared_configuration(args.configuration)
        ensure_isolated(
            args.state, source_config, source, args.clone_state, args.configuration, clone
        )
        with operation_lock(args.clone_state):
            execute(args, report, active, source_config, source, clone, clock)
