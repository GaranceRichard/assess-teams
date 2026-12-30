"""Volatile test mailbox. The relay passes one full message through a private pipe."""

import os
import sys
from datetime import UTC, datetime
from email import policy
from email.parser import BytesParser


def receive(data, recipient, job):
    message = BytesParser(policy=policy.default).parsebytes(data)
    if (
        message.defects
        or message.get_all("Message-ID") != [f"<{job}@assess-teams.local>"]
        or message.get_all("To") != [recipient]
        or not message.get_payload(decode=True)
    ):
        raise ValueError


if __name__ == "__main__":
    try:
        receive(sys.stdin.buffer.read(), *sys.argv[1:])
    except (ValueError, TypeError):
        raise SystemExit(1) from None
    print(os.getpid(), datetime.now(UTC).isoformat())
