"""Two production Django openings and a separate read-only SQLite report."""

import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from inputs import require
from snapshot import correlations, project, queues

PRAGMAS = {
    "journal_mode": "delete",
    "synchronous": 2,
    "busy_timeout": 5000,
    "foreign_keys": 1,
    "locking_mode": "normal",
    "read_uncommitted": 0,
}
DJANGO = {
    "AUTOCOMMIT": True,
    "ATOMIC_REQUESTS": False,
    "CONN_MAX_AGE": 0,
    "CONN_HEALTH_CHECKS": False,
}


def django_settings(permit, backend, dependencies):
    connection = configure_django(permit, backend, dependencies, readonly=True)
    actual = {key: connection.settings_dict[key] for key in DJANGO}
    actual["transaction_mode"] = connection.settings_dict["OPTIONS"]["transaction_mode"]
    openings = []
    for _ in range(2):
        try:
            with connection.cursor() as cursor:
                entry = {}
                for key in PRAGMAS:
                    cursor.execute(f"PRAGMA {key}")
                    entry[key] = cursor.fetchone()[0]
                cursor.execute("PRAGMA database_list")
                entry["file_matches"] = any(
                    row[1] == "main" and Path(row[2]).resolve() == permit.database
                    for row in cursor.fetchall()
                )
                openings.append(entry)
        finally:
            connection.close()
    expected = dict(PRAGMAS, file_matches=True)
    return {
        "settings": actual,
        "openings": openings,
        "ok": openings == [expected, expected]
        and actual == dict(DJANGO, transaction_mode="DEFERRED"),
    }


def readonly(permit):
    permit.check_database()
    connection = sqlite3.connect(
        permit.database.as_uri() + "?mode=ro", uri=True, timeout=5
    )
    connection.execute("PRAGMA query_only=ON")
    return closing(connection)


def report(permit, backend, *, full=False, ids=()):
    require(
        backend.is_absolute()
        and (backend / "tools/sqlite_backup_business.py").is_file(),
        "CANDIDATE_INVARIANTS_REQUIRED",
    )
    sys.path.insert(0, str(backend))
    from tools.sqlite_backup_business import check_business

    with readonly(permit) as db:
        db.execute("BEGIN")
        quick = db.execute("PRAGMA quick_check(1)").fetchall() == [("ok",)]
        fk = len(db.execute("PRAGMA foreign_key_check").fetchall())
        integrity = (
            db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            if full
            else None
        )
        if quick and fk == 0 and integrity is not False:
            check_business(db)
        return {
            "quick_check": quick,
            "foreign_key_violations": fk,
            "integrity_check": integrity,
            "ok": quick and fk == 0 and integrity is not False,
            "state": project(db, permit.organizations),
            "queues": queues(db),
            "http_logs": correlations(db, ids),
        }


def configure_django(permit, backend, dependencies, *, readonly=False):
    require(
        backend.is_absolute() and (backend / "config/settings_production.py").is_file(),
        "APPLICATION_BACKEND_REQUIRED",
    )
    require(
        dependencies.is_absolute() and (dependencies / "django").is_dir(),
        "INSTALLED_DEPENDENCIES_REQUIRED",
    )
    require(permit.configuration is not None, "PRODUCTION_CONFIGURATION_REQUIRED")
    permit.check_database()
    sys.path[0:0] = [str(backend), str(dependencies)]
    os.environ["ASSESS_CONFIG_FILE"] = str(permit.configuration)
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings_production"

    import django
    from django.conf import settings
    from django.db import connection

    require(
        Path(settings.DATABASES["default"]["NAME"]) == permit.database,
        "CONFIGURATION_DATABASE_MISMATCH",
    )
    django.setup()
    if readonly:
        require(connection.connection is None, "UNEXPECTED_OPEN_CONNECTION")
        connection.settings_dict["NAME"] = permit.database.as_uri() + "?mode=ro"
    return connection
