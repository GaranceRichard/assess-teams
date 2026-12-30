"""Upstream only. Produce isolated FK fixtures from a verified G-J ante copy."""

import argparse
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path

# Deferred FK violation only after deleting the second row. The final check must
# reject this batch and roll back the trigger's change along with the deletion.
TRIGGER = """
CREATE TRIGGER lot7_negative AFTER DELETE ON journals_logentry WHEN old.id = 2
BEGIN
    UPDATE journals_logentry SET organization_id = -77 WHERE id = 3;
END
"""


def prepare(source, digest, destination, phase):
    if phase not in ("initial", "final"):
        raise ValueError
    with source.open("rb") as original:
        if hashlib.file_digest(original, "sha256").hexdigest() != digest.lower():
            raise ValueError
        original.seek(0)
        with destination.open("xb") as target:
            for block in iter(lambda: original.read(65536), b""):
                target.write(block)
    with closing(sqlite3.connect(destination.as_uri() + "?mode=rw", uri=True)) as db:
        with db:
            rows = db.execute("SELECT id FROM journals_logentry ORDER BY id").fetchall()
            if rows != [(1,), (2,), (3,), (4,), (5,)]:
                raise ValueError
            if db.execute("SELECT 1 FROM identities_organization WHERE id=-77").fetchone():
                raise ValueError
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError
            if db.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError
            if phase == "initial":
                db.execute("PRAGMA foreign_keys=OFF")
                db.execute("UPDATE journals_logentry SET organization_id=-77 WHERE id=3")
            else:
                db.execute(TRIGGER)
            faults = db.execute("PRAGMA foreign_key_check").fetchall()
            if len(faults) != int(phase == "initial"):
                raise ValueError
    with destination.open("rb") as result:
        print(phase, hashlib.file_digest(result, "sha256").hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("sha256")
    parser.add_argument("destination", type=Path)
    parser.add_argument("phase", choices=("initial", "final"))
    args = parser.parse_args()
    try:
        prepare(args.source, args.sha256, args.destination, args.phase)
    except (OSError, sqlite3.Error, ValueError):
        raise SystemExit("fixture_refused") from None
