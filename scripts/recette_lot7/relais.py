"""Single-use loopback SMTPS receiver for isolated, fictional qualification jobs."""

import argparse
import json
import os
import re
import socket
import ssl
import subprocess
import sys
import time
from datetime import UTC, datetime
from email.parser import BytesHeaderParser
from pathlib import Path

CARDS = ("ok", "450", "550", "timeout", "drop", "lost", "blind", "hold", "stop")


def trace(event, **fields):
    print(
        json.dumps(dict(utc=datetime.now(UTC).isoformat(), pid=os.getpid(), event=event, **fields)),
        flush=True,
    )


def read_data(stream, expected):
    data = bytearray()
    while len(data) <= 262144:
        line = stream.readline(1001)
        if not line or len(line) > 1000:
            break
        if line == b".\r\n":
            message = BytesHeaderParser().parsebytes(bytes(data))
            if message.get_all("Message-ID") == [f"<{expected}@assess-teams.local>"]:
                return data
            break
        data.extend(line[1:] if line.startswith(b"..") else line)
    raise ValueError("invalid DATA")


def session(stream, card, recipient, expected):
    def reply(status):
        stream.write(status + b"\r\n")
        stream.flush()

    def require(prefix):
        line = stream.readline(1001)
        if not line.upper().startswith(prefix) or not line.endswith(b"\r\n"):
            raise ValueError("unexpected command")
        return line.strip().lower()

    if card == "timeout":
        trace("greeting_delayed")
        time.sleep(12)
        return
    reply(b"220 localhost")
    require(b"EHLO ")
    reply(b"250 localhost")
    require(b"MAIL FROM:")
    reply(b"250 OK")
    address = require(b"RCPT TO:")
    if address != f"rcpt to:<{recipient}>".encode("ascii"):
        reply(b"550 denied")
        raise ValueError("recipient mismatch")
    trace("rcpt")
    if card in ("450", "550"):
        reply(card.encode() + b" refused")
        trace("refused", code=int(card))
        return
    reply(b"250 OK")
    require(b"DATA\r\n")
    reply(b"354 continue")
    message = read_data(stream, expected)
    trace("data_matched")
    if card in ("drop", "blind"):
        trace("rejected" if card == "drop" else "observation_unavailable")
        return
    if card == "hold":
        trace("reserved")
        time.sleep(6)
    trace("accepted")
    inbox = Path(__file__).with_name("boite.py")
    if card not in ("lost", "stop"):
        reply(b"250 queued")
        trace("acknowledged")
    receipt = subprocess.run(
        [sys.executable, "-I", "-S", "-B", inbox, recipient, expected],
        input=message,
        capture_output=True,
        timeout=3,
    )
    if receipt.returncode:
        raise ValueError("mailbox refused")
    pid, when = receipt.stdout.decode("ascii").split()
    trace("received", mailbox=int(pid), delivered=when)
    if card == "stop":
        time.sleep(6)
    elif card != "lost":
        require(b"QUIT\r\n")
        reply(b"221 bye")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("card", choices=CARDS)
    parser.add_argument("port", type=int)
    parser.add_argument("certificate")
    parser.add_argument("key")
    parser.add_argument("recipient")
    parser.add_argument("job")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9._+-]+@example\.test", args.recipient):
        parser.error("fictional recipient required")
    if not re.fullmatch(r"password-[1-9][0-9]*|[a-f0-9-]{36}", args.job):
        parser.error("invalid job")
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(args.certificate, args.key)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", args.port))
        listener.listen(1)
        listener.settimeout(45)
        trace("ready", port=listener.getsockname()[1], card=args.card)
        with listener.accept()[0] as client:
            listener.close()
            client.settimeout(15)
            with context.wrap_socket(client, server_side=True) as channel:
                trace("tls", version=channel.version())
                with channel.makefile("rwb") as stream:
                    session(stream, args.card, args.recipient, args.job)
    trace("closed")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyboardInterrupt, subprocess.TimeoutExpired):
        trace("aborted")
        raise SystemExit(1) from None
