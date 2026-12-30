"""Hold a bounded SQLite writer reservation on an admitted offline clone."""

import argparse
import hashlib
import os
import sqlite3
import time
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path


def announce(event):
    print(datetime.now(UTC).isoformat(), os.getpid(), event, flush=True)


def hold(database, expected, seconds):
    path = database.resolve(strict=True)
    if not 1 <= seconds <= 30 or not database.is_absolute() or path != database:
        raise ValueError
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected.lower():
            raise ValueError
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0)) as db:
        if db.execute("PRAGMA journal_mode").fetchone() != ("delete",):
            raise ValueError
        db.execute("BEGIN IMMEDIATE")
        try:
            announce("reserved")
            time.sleep(seconds)
        finally:
            db.rollback()
    announce("released")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("database", type=Path)
    parser.add_argument("sha256")
    parser.add_argument("seconds", type=int)
    args = parser.parse_args()
    try:
        hold(args.database, args.sha256, args.seconds)
    except (OSError, sqlite3.Error, ValueError, KeyboardInterrupt):
        announce("aborted")
        raise SystemExit(1) from None
