"""CHG-REF-01 campaign orchestration and optional REP-REF-01 O07 handoff."""

import signal
import time
from multiprocessing.connection import wait

from backup_handoff import finish_backup, read_capture, start_backup
from contention import until
from drain import Drain
from inputs import Refusal, digest, require, require_clone, under
from inspect_db import report
from metrics import common, summary
from observe import observer
from peers import Peers, receive
from reconcile_o07 import reconcile_capture, reconcile_scores
from workload import lanes_from, verify_initial, worker

WARMUP = 60
MEASURE = 300
DRAIN = 60
BACKUP_AT = 60


def observe_event(monitor, tracker, evidence):
    try:
        event = receive(monitor.channel, 0)
    except Refusal as error:
        tracker.stop(str(error))
        return None
    evidence.event(event)
    if event["event"] == "failed":
        tracker.stop(event["code"])
        return None
    if event["event"] == "observation_gap":
        tracker.stop("OBSERVATION_GAP")
    elif event["event"] == "observation" and not event["health"]:
        tracker.stop("HEALTH_FAILURE")
    return monitor


def collect(args, permit, evidence, clients, monitor, measured, backup, tracker):
    active = {client.channel: client for client in clients}
    interrupted = []
    previous = signal.signal(signal.SIGINT, lambda *_: interrupted.append(True))
    try:
        while active:
            now = time.monotonic()
            if interrupted or evidence.stop.exists():
                tracker.stop("OPERATOR_STOP")
            tracker.check_time(now)
            if tracker.stopped_at is None:
                try:
                    permit.check_space()
                    if (
                        args.rep_ref
                        and backup[0] is None
                        and now >= measured + BACKUP_AT
                        and not tracker.gate.is_set()
                    ):
                        backup[0] = start_backup(args, permit, evidence, measured)
                except (Refusal, OSError) as error:
                    tracker.stop(
                        str(error) if isinstance(error, Refusal) else "CAMPAIGN_IO"
                    )
            channels = list(active)
            if monitor is not None:
                channels.append(monitor.channel)
            ready = wait(channels, timeout=tracker.wait_time(time.monotonic()))
            if not ready and time.monotonic() >= tracker.deadline:
                break
            for channel in ready:
                if channel in active:
                    if not tracker.consume(active[channel]):
                        del active[channel]
                else:
                    monitor = observe_event(monitor, tracker, evidence)
    finally:
        signal.signal(signal.SIGINT, previous)
    tracker.finish(active.values())


def execute(
    args, permit, source, evidence, plan, *, durations=(WARMUP, MEASURE, DRAIN)
):
    require_clone(permit)
    require((not args.rep_ref) or args.level == 2, "REP_REF_TWO_CLIENTS")
    if args.rep_ref:
        require(plan.get("o07_confirmed") is True, "O07_APPROVAL_NOT_ATTESTED")
    require(1 <= args.series <= 3, "INVALID_SERIES")
    lanes = lanes_from(plan, permit, args.level)
    pids = plan["pids"]
    tasks = plan["tasks"]
    require(len(set(tasks)) == len(tasks) == 5, "FIVE_TASKS_REQUIRED")
    ca_file = under(permit.root, plan["ca"]) if plan.get("ca") else None
    before = report(permit, args.backend)
    require(before["ok"], "SQLITE_INTEGRITY")
    verify_initial(lanes, before["state"])
    evidence.save("before", before)
    backup, tracker = [None], None
    start = measured = end = time.monotonic()
    failure = None
    try:
        with Peers(evidence) as pool:
            gate = pool.context.Event()
            clients = []
            for lane in lanes:
                peer = pool.start(lane["alias"], worker, permit, ca_file, lane, gate)
                pool.event(peer, 95, "ready")
                clients.append(peer)
            monitor = pool.start("o03", observer, permit, ca_file, pids, tasks)
            pool.event(monitor, 20, "ready")
            start = time.monotonic() + 1
            measured = start + durations[0]
            end = measured + durations[1]
            windows = (start, measured, end)
            evidence.save(
                "window",
                dict(
                    common(permit, source),
                    started=start,
                    measured=measured,
                    ended=end,
                    level=args.level,
                    series=args.series,
                    durations=durations,
                    plan_sha256=digest(args.plan),
                ),
            )
            tracker = Drain(gate, evidence, end, durations[2])
            for client in clients:
                client.channel.send(windows)
            collect(args, permit, evidence, clients, monitor, measured, backup, tracker)
            require(tracker.failure is None, tracker.failure)
            monitor.channel.send("final")
            final_sample = until(pool, monitor, "end_observation", timeout=45)
            require(final_sample["health"], "FINAL_HEALTH_FAILURE")
    except Refusal as error:
        failure = str(error)
    except KeyboardInterrupt:
        failure = "OPERATOR_STOP"
    finally:
        calls = tracker.calls if tracker is not None else []
        evidence.save("calls", calls)
        capture, capture_error = None, None
        if args.rep_ref:
            try:
                require(backup[0] is not None, "O07_NOT_TRIGGERED")
                finish_backup(backup[0], evidence, deadline=tracker.deadline)
                capture = read_capture(permit, evidence, args.backend, calls)
            except Exception as error:  # noqa: BLE001 - keep the ledger if inspection fails
                capture_error = (
                    str(error) if isinstance(error, Refusal) else "O07_EVIDENCE"
                )
                failure = failure or capture_error
        ids = [
            row["correlation"].replace("-", "")
            for row in calls
            if row.get("correlation")
        ]
        after = None
        try:
            after = report(permit, args.backend, ids=ids)
            evidence.save("after", after)
            require(after["ok"], "SQLITE_INTEGRITY")
        except Exception as error:  # noqa: BLE001 - keep the ledger if inspection fails
            failure = failure or (
                str(error) if isinstance(error, Refusal) else "AFTER_EVIDENCE"
            )
        if args.rep_ref:
            evidence.save(
                "o07-reconciliation",
                reconcile_capture(
                    before, after, capture, lanes, calls, missing_reason=capture_error
                ),
            )
        if not failure:
            try:
                require(
                    any(row["phase"] == "measure" for row in calls), "NO_MEASURED_CALLS"
                )
                evidence.save("scores", reconcile_scores(before, after, lanes, calls))
            except Refusal as error:
                failure = str(error)
        disposition = summary(calls, durations[1], end)
        if failure:
            disposition.update(calls_per_second=None, mutations_per_second=None)
        disposition.update(
            failure=failure,
            calls_started=len(tracker.started) if tracker else 0,
            calls_disposed=len(calls),
        )
        evidence.save("summary", disposition)
    require(failure is None, failure)
