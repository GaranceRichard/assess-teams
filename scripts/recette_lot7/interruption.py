"""Deliver SIGINT between committed batches of one approved paused run."""

import argparse
import os
import signal
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("backend")
    parser.add_argument("dependencies")
    parser.add_argument("database", type=Path)
    parser.add_argument("receipt", type=UUID)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    sys.path[:0] = [args.backend, args.dependencies]
    import django

    django.setup()
    from django.db import connection
    from journals.management.commands.purge_journals import Command
    from journals.purge_models import JournalPurgeRun

    path = args.database.resolve(strict=True)
    if path != args.database or path != Path(connection.settings_dict["NAME"]):
        raise SystemExit("database_mismatch")
    if not JournalPurgeRun.objects.filter(
        pk=args.receipt, simulation=not args.execute, status="paused"
    ).exists():
        raise SystemExit("receipt_mismatch")

    class Interrupted(Command):
        def report(self, run):
            super().report(run)
            if run.status != "paused" or connection.in_atomic_block:
                raise SystemExit("missed_barrier")
            print(datetime.now(UTC).isoformat(), os.getpid(), "SIGINT", run.cursor, flush=True)
            signal.raise_signal(signal.SIGINT)
            raise SystemExit("signal_not_delivered")

    options = ["--resume", str(args.receipt), "--max-batches", "2"]
    if args.execute:
        options.append("--execute")
    Interrupted().run_from_argv(["manage.py", "purge_journals", *options])


if __name__ == "__main__":
    main()
