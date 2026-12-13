"""Own bounded spawned peers. Only handles created here may be terminated."""

import multiprocessing
import os
import time
from contextlib import AbstractContextManager, redirect_stderr, redirect_stdout

from http_client import utc
from inputs import Refusal, require


def own_entry(channel, target, args):
    try:
        with (
            open(os.devnull, "w") as quiet,
            redirect_stderr(quiet),
            redirect_stdout(quiet),
        ):
            target(channel, *args)
    except (Exception, KeyboardInterrupt) as error:  # noqa: BLE001 - redact process boundary
        code = str(error) if isinstance(error, Refusal) else type(error).__name__
        emit(channel, "failed", code=code)
    finally:
        channel.close()


def emit(channel, event, **data):
    channel.send(
        {
            "event": event,
            "monotonic": time.monotonic(),
            "utc": utc(),
            "pid": os.getpid(),
            **data,
        }
    )


def receive(channel, timeout, expected=None):
    require(channel.poll(max(0, timeout)), "PEER_DEADLINE")
    try:
        event = channel.recv()
    except EOFError:
        raise Refusal("PEER_DISCONNECTED") from None
    if expected is not None:
        require(event == expected, "ORDER_MISMATCH")
    return event


def pause(channel, event, **data):
    emit(channel, event, **data)
    receive(channel, 30, "continue")


class Peer:
    def __init__(self, name, channel, process):
        self.name = name
        self.channel = channel
        self.process = process
        self.stopped_at_barrier = False

    def stop_at_barrier(self):
        require(self.process.is_alive(), "PEER_ALREADY_STOPPED")
        self.process.kill()
        self.stopped_at_barrier = True

    def finish(self):
        self.process.join(45 if self.name == "o03" else 2)
        if self.process.is_alive():
            self.process.kill()
            self.process.join(5)
        self.channel.close()
        require(not self.process.is_alive(), "PEER_STILL_RUNNING")
        result = self.process.exitcode
        self.process.close()
        return result


class Peers(AbstractContextManager):
    def __init__(self, evidence):
        self.context = multiprocessing.get_context("spawn")
        self.children = []
        self.evidence = evidence
        require(not evidence.stop.exists(), "OPERATOR_STOP")

    def start(self, name, target, *args):
        parent, child = self.context.Pipe()
        process = self.context.Process(target=own_entry, args=(child, target, args))
        try:
            process.start()
        except BaseException:
            parent.close()
            raise
        finally:
            child.close()
        peer = Peer(name, parent, process)
        self.children.append(peer)
        return peer

    def __exit__(self, error_type, *_):
        for peer in self.children:
            try:
                peer.channel.send("stop")
            except (OSError, ValueError):
                pass
        failed = False
        for peer in self.children:
            try:
                code = peer.finish()
                self.evidence.event(
                    {
                        "event": "joined",
                        "peer": peer.name,
                        "code": code,
                        "utc": utc(),
                        "monotonic": time.monotonic(),
                    }
                )
                failed |= code != 0 and not peer.stopped_at_barrier
            except Refusal:
                failed = True
        if error_type is None:
            require(not failed, "PEER_EXIT_FAILURE")

    def event(self, peer, timeout, expected=None, *, record=True):
        deadline = time.monotonic() + timeout
        while not peer.channel.poll(min(0.2, max(0, deadline - time.monotonic()))):
            require(not self.evidence.stop.exists(), "OPERATOR_STOP")
            require(time.monotonic() < deadline, "PEER_DEADLINE")
        event = receive(peer.channel, 0)
        if record:
            self.evidence.event(dict(event, peer=peer.name))
        if event["event"] == "failed":
            raise Refusal(event["code"])
        if expected:
            require(event["event"] == expected, "ORDER_MISMATCH")
        return event
