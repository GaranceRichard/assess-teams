"""Acknowledged order, native failure and durable controls for TEC-09."""

from cases import api
from contention import app, lock, release, trigger
from inputs import require
from inspect_db import report
from tec09_effects import completion, copy_delta, durable, row


def expect(pool, peer, name, **facts):
    event = pool.event(peer, 30, name)
    require(
        event["pid"] == peer.process.pid
        and all(event.get(key) == value for key, value in facts.items()),
        "TRANSACTION_FACT_MISMATCH",
    )
    return event


def written(pool, peer, kind):
    expect(pool, peer, "write_attempt", kind=kind, atomic=True)
    expect(pool, peer, "written", kind=kind)


def refused(pool, peer, phase):
    busy = expect(pool, peer, "busy", phase=phase)
    require(busy["code"] & 255 == 5, "NATIVE_BUSY_REQUIRED")
    expect(pool, peer, "rolled_back")
    diagnostic = expect(
        pool,
        peer,
        "sqlite",
        operation="http",
        outcome="non_replayable",
        attempt=1,
        sqlite_code=busy["code"],
    )
    result = expect(pool, peer, "result", status=500, busy=True)
    require(
        result["correlation"] and result["correlation"] == diagnostic["correlation_id"],
        "BUSY_CORRELATION",
    )
    return result


def rollback(pool, args, permit, plan, old):
    actor = plan["actors"][0]
    data = plan["first"]
    reader = lock(pool, permit, "reader")
    writer = app(pool, args, permit, "mutation", actor, api("copy", data), args.case)
    trigger(pool, reader)
    writer.channel.send("go")
    for kind in ("organization", "counter", "version", "questions", "activity"):
        written(pool, writer, kind)
    pending = expect(pool, writer, "before_commit")["state"]
    copy_delta(old, pending, data["evaluation"], actor["id"])
    writer.channel.send("continue")
    expect(pool, writer, "commit_attempt")
    result = refused(pool, writer, "commit")
    released = release(pool, reader)
    require(result["monotonic"] <= released["monotonic"], "EARLY_RELEASE")
    return result


def double_finalize(pool, args, permit, plan, before):
    operation = api("finalize", plan["first"])
    target = plan["first"]["run"]
    actors = plan["actors"]
    left, right = [
        app(pool, args, permit, name, actor, operation, args.case)
        for name, actor in zip(("premier", "second"), actors, strict=True)
    ]
    for peer, actor in zip((left, right), actors, strict=True):
        peer.channel.send("go")
        expect(
            pool,
            peer,
            "run_read",
            actor=actor["id"],
            run=target,
            state="in_progress",
            has_notes=True,
            missing=False,
        )
    left.channel.send("continue")
    written(pool, left, "completion")
    written(pool, left, "activity")
    pending = expect(pool, left, "before_commit")["state"]
    expected = completion(before["state"], pending, target, actors[0]["id"])
    right.channel.send("continue")
    expect(pool, right, "write_attempt", kind="completion", atomic=True)
    loser = refused(pool, right, "completion")
    left.channel.send("continue")
    expect(pool, left, "commit_attempt")
    expect(pool, left, "committed")
    final = row(expected, "runs", target)
    winner = expect(
        pool,
        left,
        "result",
        status=200,
        busy=False,
        actor=actors[0]["id"],
        run=target,
        author=actors[0]["id"],
        author_name=final["completed_by_name"],
        completed_at=final["completed_at"],
    )
    require(winner["completion_sha256"], "NO_COMPLETION")
    results = [winner, loser]
    for index, actor in enumerate(actors):
        snapshot = report(permit, args.backend, full=True)
        pool.evidence.save(f"before-repeat-{index}", snapshot)
        durable(before, snapshot, expected)
        witness = app(
            pool, args, permit, f"repeat-{index}", actor, operation, "repeat_finalize"
        )
        witness.channel.send("go")
        expect(pool, witness, "snapshot_read")
        results.append(
            expect(
                pool,
                witness,
                "result",
                status=200,
                busy=False,
                actor=actor["id"],
                provenance_sha256=winner["provenance_sha256"],
            )
        )
    correlations = {item["correlation"] for item in results}
    require(None not in correlations and len(correlations) == 4, "HTTP_CORRELATIONS")
    return results, expected
