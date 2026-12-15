"""Bounded SQLite locks on a guarded clone and the two permitted retry paths."""

import sqlite3
import time
import uuid
from contextlib import closing

from actions import app_peer
from cases import api
from inputs import positive_id, require, require_clone
from peers import emit, receive


def lock_peer(channel, permit, mode):
    require_clone(permit)
    emit(channel, "ready")
    receive(channel, 120, "go")
    with closing(
        sqlite3.connect(permit.database.as_uri() + "?mode=rw", uri=True, timeout=5)
    ) as db:
        require(
            db.execute("PRAGMA journal_mode").fetchone() == ("delete",), "JOURNAL_MODE"
        )
        if mode == "reader":
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            db.execute("SELECT COUNT(*) FROM sqlite_master").fetchone()
        else:
            db.execute("BEGIN IMMEDIATE")
        emit(channel, "lock_held", mode=mode)
        released = False
        try:
            timeout = 0.2 if mode == "short" else 30
            if channel.poll(timeout):
                released = channel.recv() == "continue"
            else:
                released = mode == "short"
        finally:
            db.rollback()
        emit(channel, "lock_released", approved=released)
        require(released, "INJECTOR_DEADLINE_OR_ABORT")


def until(pool, peer, expected, timeout=30):
    deadline = time.monotonic() + timeout
    while True:
        event = pool.event(peer, max(0, deadline - time.monotonic()))
        if event["event"] == expected:
            return event
        require(event["event"] != "result", "EXPECTED_BOUNDARY_MISSING")


def outcome(pool, peer, status, *, busy=False, value=None):
    result = until(pool, peer, "result")
    require(
        result["status"] == status and result["busy"] == busy,
        "UNEXPECTED_CANDIDATE_RESULT",
    )
    if value is not None:
        require(result.get("value") == value, "UNEXPECTED_WORKER_STATE")
    return result


def app(pool, args, permit, name, actor, operation, hold=None):
    child = pool.start(
        name, app_peer, permit, args.backend, args.dependencies, actor, operation, hold
    )
    pool.event(child, 90, "ready")
    return child


def lock(pool, permit, mode):
    child = pool.start("injecteur", lock_peer, permit, mode)
    pool.event(child, 20, "ready")
    return child


def trigger(pool, holder):
    holder.channel.send("go")
    return pool.event(holder, 10, "lock_held")


def release(pool, holder, *, short=False):
    if not short:
        holder.channel.send("continue")
    event = until(pool, holder, "lock_released")
    require(event["approved"], "INJECTOR_DEADLINE_OR_ABORT")
    return event


def api_lock(pool, args, permit, mode, actor, operation, status=201):
    holder = lock(pool, permit, mode)
    writer = app(
        pool,
        args,
        permit,
        "mutation",
        actor,
        operation,
        "commit" if mode == "reader" else None,
    )
    held = trigger(pool, holder)
    writer.channel.send("go")
    attempt = until(pool, writer, "write_attempt")
    require(held["monotonic"] <= attempt["monotonic"], "LOCK_ORDER_NOT_PROVED")
    if mode == "short":
        closed = release(pool, holder, short=True)
        require(
            attempt["monotonic"] < closed["monotonic"], "SHORT_LOCK_OVERLAP_NOT_PROVED"
        )
        return outcome(pool, writer, status)
    if mode == "reader":
        until(pool, writer, "before_commit")
        writer.channel.send("continue")
        until(pool, writer, "rolled_back")
    result = outcome(pool, writer, 500, busy=True)
    release(pool, holder)
    return result


def retries(pool, args, permit, plan, worker, mode, disposition):
    data = plan["first"]
    key = "password_job" if worker == "password" else "schedule"
    operation = worker, positive_id(data[key])
    holder = lock(pool, permit, mode)
    operation_peer = app(
        pool,
        args,
        permit,
        worker,
        None,
        operation,
        "retry" if disposition != "exhaust" else None,
    )
    modifier = None
    if disposition == "recheck":
        action = "deactivate" if worker == "password" else "archive"
        modifier = app(
            pool, args, permit, "precondition", plan["actors"][0], api(action, data)
        )
    trigger(pool, holder)
    operation_peer.channel.send("go")
    until(pool, operation_peer, "write_attempt")
    if disposition == "exhaust":
        result = outcome(pool, operation_peer, 1, busy=True)
        release(pool, holder)
        return result
    until(pool, operation_peer, "retry")
    release(pool, holder)
    expected = "sent" if worker == "password" else True
    if modifier:
        modifier.channel.send("go")
        outcome(pool, modifier, 200 if worker == "password" else 204)
        expected = "discarded" if worker == "password" else False
    operation_peer.channel.send("continue")
    return outcome(pool, operation_peer, 0, value=expected)


def smtp(pool, args, permit, plan, *, crash=False):
    job = str(uuid.UUID(plan["first"]["email_job"]))
    worker = app(pool, args, permit, "remise", None, ("email", job), "smtp")
    holder = None if crash else lock(pool, permit, "writer")
    worker.channel.send("go")
    until(pool, worker, "smtp_accepted")
    if crash:
        worker.stop_at_barrier()
        return {"status": "process_stopped_after_smtp"}
    trigger(pool, holder)
    worker.channel.send("continue")
    result = outcome(pool, worker, 1, busy=True)
    release(pool, holder)
    return result


def stop_transaction(pool, args, permit, plan):
    actor = plan["actors"][0]
    worker = app(
        pool,
        args,
        permit,
        "transaction",
        actor,
        api("create_team", plan["first"]),
        "commit",
    )
    worker.channel.send("go")
    until(pool, worker, "before_commit")
    worker.stop_at_barrier()
    return {"status": "process_stopped_before_commit"}
