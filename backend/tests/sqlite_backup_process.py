"""Independent SQLite writers committing business data and journal in one transaction."""

import multiprocessing
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

from tools.sqlite_backup_bundle import create_bundle, verify_bundle
from tools.sqlite_backup_files import digest


def writer(source, pipe, prefix, hold):
    try:
        with closing(sqlite3.connect(source, timeout=10)) as connection:
            pipe.send("ready")
            assert pipe.recv() == "go"
            for index in range(12):
                marker = f"concurrent-{prefix}-{index}"
                connection.execute("BEGIN IMMEDIATE")
                cursor = connection.execute(
                    "INSERT INTO identities_organization(name) VALUES(?)", (marker,)
                )
                identifier = cursor.lastrowid
                if hold and index == 0:
                    pipe.send("half")
                    assert pipe.recv() == "continue"
                connection.execute(
                    """INSERT INTO journals_activityentry
                    (created_at,organization_id,organization_origin_id,organization_name,
                     actor_name,team_name,target_user_name,action,description)
                    VALUES(datetime('now'),?,?,?,'','','','organization_created',?)""",
                    (identifier, identifier, marker, marker),
                )
                connection.commit()
            pipe.send("done")
    finally:
        pipe.close()


def receive(pipe, expected):
    assert pipe.poll(20), "writer did not signal"
    assert pipe.recv() == expected


def exercise(config, source, journal, repeat):
    with closing(sqlite3.connect(source)) as connection:
        assert connection.execute(f"PRAGMA journal_mode={journal}").fetchone() == (journal.lower(),)
        connection.execute("CREATE TABLE backup_padding(data BLOB)")
        connection.execute("INSERT INTO backup_padding VALUES(randomblob(4194304))")
        connection.commit()
    context = multiprocessing.get_context("spawn")
    peers = []
    try:
        for index in range(2):
            parent, child = context.Pipe()
            process = context.Process(
                target=writer, args=(str(source), child, f"{repeat}-{index}", index == 0)
            )
            process.start()
            child.close()
            peers.append((process, parent))
            receive(parent, "ready")
        peers[0][1].send("go")
        receive(peers[0][1], "half")
        released = False

        def progress(status, remaining, total):
            nonlocal released
            if not released:
                released = True
                peers[0][1].send("continue")
                peers[1][1].send("go")
            # Permit writer commits between API backup steps; no source lock is retained here.
            time.sleep(0.003)

        bundle = create_bundle(
            config, confirmed=True, inventory_confirmed=True, progress=progress, timeout=30
        )
        assert released
        for process, pipe in peers:
            receive(pipe, "done")
            process.join(10)
            assert process.exitcode == 0
        verify_bundle(bundle, digest(bundle / "manifest.json"), confirmed=True)
        with closing(sqlite3.connect(source)) as connection:
            assert connection.execute(
                "SELECT count(*) FROM identities_organization"
            ).fetchone() == (25,)
            connection.execute("INSERT INTO identities_organization(name) VALUES('After backup')")
            connection.commit()
        with closing(sqlite3.connect(bundle / "database.sqlite3")) as connection:
            assert connection.execute(
                "SELECT count(*) FROM identities_organization WHERE name='Before backup'"
            ).fetchone() == (1,)
            assert connection.execute(
                "SELECT count(*) FROM identities_organization WHERE name='After backup'"
            ).fetchone() == (0,)
            organizations = {
                r[0]
                for r in connection.execute(
                    "SELECT name FROM identities_organization WHERE name LIKE 'concurrent-%'"
                )
            }
            activities = {
                r[0] for r in connection.execute("SELECT description FROM journals_activityentry")
            }
            assert organizations == activities
    finally:
        for process, pipe in peers:
            if process.is_alive():
                process.terminate()
            process.join(10)
            pipe.close()


if __name__ == "__main__":
    config, source, journal, repeat = sys.argv[1:]
    exercise(Path(config), Path(source), journal, repeat)
