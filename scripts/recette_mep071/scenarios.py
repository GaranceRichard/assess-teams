"""Deterministic order and durable inspection for documented clone scenarios."""

from cases import PAIRS, api
from checks import check_post_state
from contention import api_lock, app, outcome, retries, smtp, stop_transaction, until
from inputs import require, require_clone
from inspect_db import report
from metrics import common
from peers import Peers
from tec09 import double_finalize, rollback
from tec09_boundaries import CASES
from tec09_effects import durable, precondition

TECHNICAL = {
    "write_short",
    "write_busy",
    "commit_rollback",
    "api_commit_rollback",
    "api_nominal",
    "archive_nominal",
    "smtp_busy",
    "stop_smtp",
    "stop_transaction",
    *(
        f"{worker}_{link}_{outcome}"
        for worker in ("password", "due")
        for link in ("reader", "writer")
        for outcome in ("release", "exhaust", "recheck")
    ),
}


def paired(pool, args, permit, plan, case):
    first, second, accepted, rejected, order = PAIRS[case]
    actor, other = plan["actors"]
    common_data = plan["first"]
    different = {**common_data, **plan.get("second", {})}
    left = app(
        pool,
        args,
        permit,
        "premier",
        actor,
        api(first, common_data),
        "commit" if order in {"wait", "busy"} else None,
    )
    right = app(
        pool,
        args,
        permit,
        "second",
        other,
        api(second, different),
        "source" if order == "source" else None,
    )
    if order == "source":
        right.channel.send("go")
        until(pool, right, "source_read")
    left.channel.send("go")
    if order in {"wait", "busy"}:
        until(pool, left, "before_commit")
        right.channel.send("go")
        until(pool, right, "write_attempt")
        if order == "busy":
            other_result = outcome(pool, right, rejected, busy=True)
        left.channel.send("continue")
    first_result = outcome(pool, left, accepted)
    if order == "source":
        right.channel.send("continue")
    if order == "serial":
        right.channel.send("go")
    if order != "busy":
        other_result = outcome(pool, right, rejected)
    results = [first_result, other_result]
    if case == "score_finalize":
        results.append(
            single(pool, args, permit, actor, api("finalize", common_data), 200)
        )
    if first == "finalize" or case == "score_finalize":
        for user in (actor, other):
            results.append(
                single(pool, args, permit, user, api("finalize", common_data), 200)
            )
    representations = {
        row["completion_sha256"] for row in results if row.get("completion_sha256")
    }
    require(len(representations) <= 1, "FINALIZATION_PROVENANCE_CHANGED")
    return results


def single(pool, args, permit, actor, operation, status):
    peer = app(pool, args, permit, "témoin", actor, operation)
    peer.channel.send("go")
    return outcome(pool, peer, status)


def technical(pool, args, permit, plan, case):
    actor = plan["actors"][0] if plan.get("actors") else None
    data = plan["first"]
    if case in {"api_nominal", "archive_nominal"}:
        kind = "create_team" if case == "api_nominal" else "archive"
        return single(
            pool,
            args,
            permit,
            actor,
            api(kind, data),
            201 if kind == "create_team" else 204,
        )
    if case in {"write_short", "write_busy", "api_commit_rollback"}:
        mode = {
            "write_short": "short",
            "write_busy": "writer",
            "api_commit_rollback": "reader",
        }[case]
        kind = data.get("operation", "create_team")
        require(kind in {"copy", "create_team", "archive"}, "INVALID_CONTENTION_ACTION")
        return api_lock(
            pool,
            args,
            permit,
            mode,
            actor,
            api(kind, data),
            status=204 if kind == "archive" else 201,
        )
    if case in {"smtp_busy", "stop_smtp"}:
        return smtp(pool, args, permit, plan, crash=case == "stop_smtp")
    if case == "stop_transaction":
        return stop_transaction(pool, args, permit, plan)
    worker, mode, disposition = case.split("_")
    return retries(pool, args, permit, plan, worker, mode, disposition)


def execute(args, permit, source, evidence, plan):
    require_clone(permit)
    require(
        plan["workers_suspended"] is True
        and plan["background_writers_suspended"] is True,
        "QUIESCENT_INJECTION_CLONE_REQUIRED",
    )
    case = args.case
    require(case in PAIRS or case in TECHNICAL, "UNKNOWN_SCENARIO")
    actors = plan.get("actors", [])
    if case in PAIRS:
        require(
            len(actors) == 2 and actors[0]["id"] != actors[1]["id"],
            "DISTINCT_ACTORS_REQUIRED",
        )
    if "organization" in plan["first"]:
        require(
            plan["first"]["organization"] in permit.organizations, "ORGANIZATION_SCOPE"
        )
    evidence.save("scenario", dict(common(permit, source), scenario=case))
    before = report(permit, args.backend, full=True)
    require(before["ok"], "SQLITE_INTEGRITY")
    evidence.save("before", before)
    expected = before["state"]
    if case in CASES:
        precondition(case, plan, expected)
        evidence.save(
            "target",
            {
                "actors": [actor["id"] for actor in actors],
                "run": plan["first"]["run"],
                "evaluation": plan["first"].get("evaluation")
                if case == "commit_rollback"
                else None,
            },
        )
    try:
        with Peers(evidence) as pool:
            if case == "double_finalize":
                results, expected = double_finalize(pool, args, permit, plan, before)
            elif case == "commit_rollback":
                results = rollback(pool, args, permit, plan, expected)
            elif case in PAIRS:
                results = paired(pool, args, permit, plan, case)
            else:
                results = technical(pool, args, permit, plan, case)
    finally:
        after = report(permit, args.backend, full=True)
        evidence.save("after", after)
    evidence.save("results", results)
    if case in CASES:
        durable(before, after, expected)
    check_post_state(case, before, after, plan["first"])
