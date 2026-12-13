"""Deterministic stop, queue ordering and request ledger regressions."""

from collections import deque
from threading import Event
from types import SimpleNamespace

import campaign
import pytest
import workload
from drain import Drain, call_key


def start(client, when=0):
    return {
        "event": "start",
        "client": client,
        "kind": "score",
        "cycle": 0,
        "phase": "measure",
        "monotonic": when,
        "score": 0,
        "utc": "test",
    }


def reply(client, when, outcome):
    return dict(
        start(client),
        event="call",
        outcome=outcome,
        finished=when,
        finished_utc="test",
        elapsed_ms=when * 1000,
        status=500 if outcome == "busy" else 204,
        correlation=None,
    )


class Channel:
    def __init__(self, clock, *messages):
        self.clock = clock
        self.messages = deque(messages)

    def poll(self, _timeout=0):
        return bool(self.messages and self.messages[0][0] <= self.clock.now)

    def recv(self):
        return self.messages.popleft()[1]


@pytest.mark.parametrize("response_time", [1, 10, 40, 61, 62, None])
def test_busy_drains_the_other_launched_write_once(
    tmp_path, monkeypatch, response_time
):
    clock = SimpleNamespace(now=0)
    monkeypatch.setattr(campaign.time, "monotonic", lambda: clock.now)
    first = Channel(
        clock, (0, start("a")), (1, reply("a", 1, "busy")), (1, {"event": "done"})
    )
    tail = (
        []
        if response_time is None
        else [
            (response_time, reply("b", response_time, "success")),
            (response_time, {"event": "done"}),
        ]
    )
    second = Channel(clock, (0, start("b")), *tail)

    def wait(channels, timeout):
        ready = [channel for channel in channels if channel.poll()]
        if not ready:
            clock.now = min(
                [clock.now + timeout]
                + [channel.messages[0][0] for channel in channels if channel.messages]
            )
        return [channel for channel in channels if channel.poll()]

    monkeypatch.setattr(campaign, "wait", wait)
    events = []
    evidence = SimpleNamespace(event=events.append, stop=tmp_path / "stop")
    expired = []
    clients = [
        SimpleNamespace(
            channel=first, name="a", stop_at_barrier=lambda: expired.append("a")
        ),
        SimpleNamespace(
            channel=second, name="b", stop_at_barrier=lambda: expired.append("b")
        ),
    ]
    tracker = Drain(Event(), evidence, end=300, seconds=60)
    campaign.collect(
        SimpleNamespace(rep_ref=False),
        SimpleNamespace(check_space=lambda: None),
        evidence,
        clients,
        None,
        0,
        [None],
        tracker,
    )
    assert tracker.failure == "NOMINAL_BUSY"
    assert tracker.gate.is_set() and tracker.deadline == 61
    assert (
        tracker.started == {call_key(row) for row in tracker.calls}
        and len(tracker.calls) == 2
    )
    assert tracker.calls[0]["outcome"] == "busy"
    if response_time is None or response_time > 61:
        assert clock.now == 61 and expired == ["b"]
        assert tracker.calls[1]["outcome"] == "undetermined"
        assert tracker.calls[1]["reason"] == "DRAIN_EXCEEDED"
    else:
        assert not expired
        assert tracker.calls[1]["outcome"] == "success"
        assert tracker.calls[1]["call_deadline_exceeded"] == (response_time > 30)
    final = events[-1]
    assert final["started"] == final["disposed"] == 2


def test_transport_timeout_cannot_establish_a_write_outcome(tmp_path):
    evidence = SimpleNamespace(event=lambda _: None, stop=tmp_path / "stop")
    tracker = Drain(Event(), evidence, end=300, seconds=60)
    client = SimpleNamespace(name="a")
    tracker.remember(client, start("a"))
    row = dict(reply("a", 30, "timeout"), status=None)
    tracker.reply(client, row)
    assert tracker.calls[0]["outcome"] == tracker.calls[0]["effect"] == "undetermined"
    assert tracker.failure == "CALL_TIMEOUT_EFFECT_UNDETERMINED"
    assert not tracker.pending


@pytest.mark.parametrize("outcome", ["success", "busy"])
def test_no_new_http_request_when_stop_occurs_in_current_request(monkeypatch, outcome):
    monkeypatch.setattr(workload.time, "monotonic", lambda: 1)
    stop = Event()
    sent, network = [], []

    def result(*args):
        network.append(args)
        stop.set()
        return {"outcome": outcome, "status": 200 if outcome == "success" else 500}

    monkeypatch.setattr(workload, "action", result)
    channel = SimpleNamespace(poll=lambda _: False, send=sent.append)
    lane = {"alias": "a", "run": 1, "question": 2, "family": 3, "results_version": 4}
    workload.run_cycles(channel, None, lane, stop, (0, 0, 100))
    assert len(network) == 1
    assert [row["event"] for row in sent] == ["start", "call"]
    assert call_key(sent[0]) == call_key(sent[1])
