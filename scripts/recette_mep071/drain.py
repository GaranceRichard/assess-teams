"""Keep a single terminal disposition for every observed HTTP admission."""

import time

from http_client import CALL_TIMEOUT, utc
from inputs import Refusal, require
from peers import receive


def call_key(row):
    return row["client"], row["cycle"], row["kind"]


class Drain:
    def __init__(self, gate, evidence, end, seconds):
        self.gate = gate
        self.evidence = evidence
        self.end = end
        self.seconds = seconds
        self.started = set()
        self.pending = {}
        self.calls = []
        self.stopped_at = None
        self.deadline = end + seconds
        self.failure = None

    def stop(self, reason=None, *, at=None):
        if self.stopped_at is None:
            self.gate.set()
            self.stopped_at = min(self.end, time.monotonic() if at is None else at)
            self.deadline = self.stopped_at + self.seconds
            self.evidence.event(
                {
                    "event": "drain_started",
                    "reason": reason or "admissions_closed",
                    "monotonic": self.stopped_at,
                    "deadline": self.deadline,
                    "utc": utc(),
                }
            )
        if at is not None and at < self.stopped_at:
            self.stopped_at = at
            self.deadline = at + self.seconds
            self.evidence.event(
                {
                    "event": "drain_start_refined",
                    "reason": reason,
                    "monotonic": at,
                    "deadline": self.deadline,
                    "utc": utc(),
                }
            )
        if reason and self.failure is None:
            self.failure = reason

    def remember(self, peer, event):
        key = call_key(event)
        require(
            peer.name not in self.pending and key not in self.started, "DUPLICATE_START"
        )
        self.started.add(key)
        self.pending[peer.name] = event
        self.evidence.event(dict(event, peer=peer.name))

    def terminal(self, name, event):
        self.evidence.event(dict(event, peer=name))
        self.calls.append(event)

    def unknown(self, name, reason, *, late=None):
        start = self.pending.pop(name)
        now = time.monotonic()
        event = dict(
            start,
            event="call",
            outcome="undetermined",
            effect="undetermined",
            reason=reason,
            finished=now,
            finished_utc=utc(),
            elapsed_ms=None,
            correlation=None,
        )
        if late is not None:
            event["late_response"] = {
                key: late.get(key)
                for key in (
                    "status",
                    "outcome",
                    "finished",
                    "finished_utc",
                    "correlation",
                )
            }
        self.terminal(name, event)

    def reply(self, peer, event):
        start = self.pending.get(peer.name)
        require(
            start is not None and call_key(start) == call_key(event),
            "UNCORRELATED_RESPONSE",
        )
        outcome = event["outcome"]
        if event["elapsed_ms"] > CALL_TIMEOUT * 1000 or outcome == "timeout":
            self.stop(
                "CALL_TIMEOUT_EFFECT_UNDETERMINED", at=start["monotonic"] + CALL_TIMEOUT
            )
        elif outcome != "success" and outcome != "stopped_before_transport":
            self.stop("NOMINAL_" + outcome.upper(), at=event["finished"])
        if event["finished"] > self.deadline:
            self.stop("DRAIN_EXCEEDED")
            self.unknown(peer.name, "DRAIN_EXCEEDED", late=event)
            return
        self.pending.pop(peer.name)
        event["call_deadline_exceeded"] = event["elapsed_ms"] > CALL_TIMEOUT * 1000
        if outcome == "stopped_before_transport":
            event.update(
                outcome="unexpected_error", reason=outcome, effect="not_dispatched"
            )
        elif outcome == "timeout" or (
            event["kind"] == "score" and event.get("status") is None
        ):
            event.update(outcome="undetermined", reason=outcome, effect="undetermined")
        self.terminal(peer.name, event)

    def consume(self, peer):
        """Return False when this peer cannot produce any more events."""
        try:
            event = receive(peer.channel, 0)
        except Refusal as error:
            self.stop(str(error))
            if peer.name in self.pending:
                self.unknown(peer.name, "PEER_DISCONNECTED")
            return False
        kind = event["event"]
        if kind == "start":
            self.remember(peer, event)
        elif kind == "call":
            self.reply(peer, event)
        else:
            self.evidence.event(dict(event, peer=peer.name))
            if kind == "failed" or peer.name in self.pending:
                self.stop(event.get("code", "MISSING_RESPONSE"))
                if peer.name in self.pending:
                    self.unknown(peer.name, "MISSING_RESPONSE")
            return False
        return True

    def check_time(self, now):
        if now >= self.end or self.gate.is_set():
            self.stop()
        for event in self.pending.values():
            expiration = event["monotonic"] + CALL_TIMEOUT
            if now >= expiration:
                self.stop("CALL_TIMEOUT_EFFECT_UNDETERMINED", at=expiration)

    def wait_time(self, now):
        deadlines = [now + 0.2, self.deadline]
        if self.stopped_at is None:
            deadlines.append(self.end)
        for event in self.pending.values():
            expiration = event["monotonic"] + CALL_TIMEOUT
            if expiration > now:
                deadlines.append(expiration)
        return max(0, min(deadlines) - now)

    def finish(self, expired_peers):
        expired = bool(expired_peers)
        if expired:
            self.stop("DRAIN_EXCEEDED")
            for peer in expired_peers:
                try:
                    peer.stop_at_barrier()
                except Refusal as error:
                    if str(error) != "PEER_ALREADY_STOPPED":
                        raise
        for name in list(self.pending):
            self.unknown(name, "DRAIN_EXCEEDED" if expired else "MISSING_RESPONSE")
        require(
            self.started == {call_key(row) for row in self.calls}
            and len(self.started) == len(self.calls),
            "INCOMPLETE_CALL_LEDGER",
        )
        self.evidence.event(
            {
                "event": "drain_finished",
                "utc": utc(),
                "monotonic": time.monotonic(),
                "started": len(self.started),
                "disposed": len(self.calls),
                "expired": expired,
            }
        )
