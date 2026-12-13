"""CHG-REF-01 campaign orchestration and optional REP-REF-01 O07 handoff."""

import time
from multiprocessing.connection import wait

from backup_handoff import finish_backup, start_backup
from contention import until
from http_client import CALL_TIMEOUT, utc
from inputs import Refusal, digest, require, require_clone, under
from inspect_db import report
from metrics import common, summary
from observe import observer
from peers import Peers
from workload import lanes_from, verify_initial, worker

WARMUP = 60
MEASURE = 300
DRAIN = 60
BACKUP_AT = 60


def collect(
    args, permit, evidence, pool, clients, monitor, windows, calls, backup, drain
):
    _, measured, end = windows
    active = {client.channel: client for client in clients}
    pending = {}
    earliest_error = None
    while active:
        now = time.monotonic()
        if args.rep_ref and backup[0] is None and now >= measured + BACKUP_AT:
            backup[0] = start_backup(args, permit, evidence, measured)
        if (permit.root / "STOP-MEP071").exists():
            raise Refusal("OPERATOR_STOP")
        permit.check_space()
        deadlines = [end + drain, now + 0.2]
        deadlines.extend(row["monotonic"] + CALL_TIMEOUT for row in pending.values())
        ready = wait([*active, monitor.channel], timeout=max(0, min(deadlines) - now))
        for channel in ready:
            peer = active.get(channel, monitor)
            event = pool.event(peer, 0, record=False)
            if event["event"] == "call" and event["elapsed_ms"] > CALL_TIMEOUT * 1000:
                event.update(outcome="timeout", effect="undetermined")
            evidence.event(dict(event, peer=peer.name))
            name = event["event"]
            if name == "start":
                pending[channel] = event
            elif name == "call":
                pending.pop(channel)
                calls.append(event)
                if event["outcome"] != "success":
                    earliest_error = event["outcome"]
                    break
            elif name == "done":
                active.pop(channel)
            elif name == "observation":
                require(event["health"], "HEALTH_FAILURE")
            elif name == "observation_gap":
                require(False, "OBSERVATION_GAP")
        if earliest_error:
            raise Refusal("NOMINAL_" + earliest_error.upper())
        now = time.monotonic()
        for event in pending.values():
            if now >= event["monotonic"] + CALL_TIMEOUT:
                timeout = dict(
                    event,
                    event="call",
                    outcome="timeout",
                    finished=now,
                    finished_utc=utc(),
                    elapsed_ms=CALL_TIMEOUT * 1000,
                    correlation=None,
                    effect="undetermined",
                )
                evidence.event(timeout)
                calls.append(timeout)
                raise Refusal("CALL_TIMEOUT_EFFECT_UNDETERMINED")
        require(now < end + drain, "DRAIN_EXCEEDED")


def reconcile(before, after, lanes, calls):
    require(after["ok"], "SQLITE_INTEGRITY")
    old = before["state"]
    new = after["state"]
    require(
        old["versions"] == new["versions"] and old["families"] == new["families"],
        "VERSION_PROVENANCE_CHANGED",
    )
    current = {row["id"]: row for row in new["runs"]}
    prior = {row["id"]: row for row in old["runs"]}
    notes = {row["id"]: row for row in new["notes"]}
    lane_by_run = {lane["run"]: lane for lane in lanes}
    latest = {
        row["client"]: row["score"]
        for row in calls
        if row["kind"] == "score" and row["outcome"] == "success"
    }
    for run_id, state in prior.items():
        require(current.get(run_id) == state, "RUN_PROVENANCE_CHANGED")
    for row in old["notes"]:
        expected = dict(row)
        lane = lane_by_run.get(row["run_id"])
        if lane and row["source_question_id"] == lane["question"]:
            expected["score"] = latest.get(lane["alias"], row["score"])
        require(notes.get(row["id"]) == expected, "DURABLE_NOTE_MISMATCH")
    return latest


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
    calls, backup = [], [None]
    start = measured = end = time.monotonic()
    failure = None
    try:
        with Peers(evidence) as pool:
            clients = []
            for lane in lanes:
                peer = pool.start(lane["alias"], worker, permit, ca_file, lane)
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
            for client in clients:
                client.channel.send(windows)
            collect(
                args,
                permit,
                evidence,
                pool,
                clients,
                monitor,
                windows,
                calls,
                backup,
                durations[2],
            )
            monitor.channel.send("final")
            final_sample = until(pool, monitor, "end_observation", timeout=45)
            require(final_sample["health"], "FINAL_HEALTH_FAILURE")
            if args.rep_ref:
                require(backup[0] is not None, "O07_NOT_TRIGGERED")
    except Refusal as error:
        failure = str(error)
    finally:
        try:
            finish_backup(backup[0], evidence, deadline=end + durations[2])
        except Refusal as error:
            failure = failure or str(error)
        ids = [
            row["correlation"].replace("-", "")
            for row in calls
            if row.get("correlation")
        ]
        after = report(permit, args.backend, ids=ids)
        evidence.save("after", after)
        disposition = dict(summary(calls, durations[1], end), failure=failure)
        evidence.save("summary", disposition)
    require(failure is None, failure)
    require(any(row["phase"] == "measure" for row in calls), "NO_MEASURED_CALLS")
    evidence.save("scores", reconcile(before, after, lanes, calls))
