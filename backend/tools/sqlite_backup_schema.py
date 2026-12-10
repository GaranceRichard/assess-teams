"""Compare managed SQLite objects with a trusted, migration-derived reference."""

import json
import re
import subprocess
import sys
from functools import cache
from pathlib import Path, PurePosixPath

import django
from django.conf import settings
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from tools.sqlite_backup_files import APP_FOLDERS, BackupError, application_files, digest, require

BACKEND = Path(__file__).resolve().parents[1]
SETTINGS_PATH = "application/config/settings_base.py"
DDL_BOUNDARY = re.compile(
    r""" '(?:[^']|'')*' | "(?:[^"]|"")*" | \[[^\]]*\] | `(?:[^`]|``)*`
        | --[^\r\n]* | /\*.*?\*/ | [(),] """,
    re.VERBOSE | re.DOTALL,
)
TABLE_CONSTRAINT = re.compile(r"^(CONSTRAINT|PRIMARY|UNIQUE|CHECK|FOREIGN)\b", re.IGNORECASE)


def read_schema(database):
    return database.execute(
        "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
    ).fetchall()


def read_migrations(database):
    return database.execute("SELECT app,name FROM django_migrations ORDER BY app,name").fetchall()


def is_schema_input(restore_path):
    path = PurePosixPath(restore_path)
    if restore_path == SETTINGS_PATH:
        return True
    if (
        len(path.parts) < 3
        or path.parts[0] != "application"
        or path.parts[1] not in APP_FOLDERS
        or path.suffix != ".py"
    ):
        return False
    return path.parts[2] in {"migrations", "models"} or (
        len(path.parts) == 3 and (path.name == "models.py" or path.name.endswith("_models.py"))
    )


@cache
def trusted_inputs(backend=BACKEND):
    paths = {
        f"application/{path.relative_to(backend).as_posix()}": path
        for path in application_files(backend)
    }
    return {name: digest(path) for name, path in paths.items() if is_schema_input(name)}


@cache
def trusted_reference(backend=BACKEND):
    script = (
        "import json, sys; sys.path[:0] = sys.argv[1:]; "
        "from tools.sqlite_backup_schema import reference_from_local_migrations; "
        "print(json.dumps(reference_from_local_migrations()))"
    )
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-S",
                "-B",
                "-c",
                script,
                str(backend),
                str(Path(django.__file__).resolve().parents[1]),
            ],
            cwd=backend,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise BackupError("SCHEMA_REFERENCE_UNAVAILABLE") from None
    require(result.returncode == 0, "SCHEMA_REFERENCE_UNAVAILABLE")
    return json.loads(result.stdout)


def table_definition(sql):
    """Ignore column declaration order while preserving each complete SQL clause."""
    tokens = iter(DDL_BOUNDARY.finditer(sql))
    opening = next((token for token in tokens if token.group() == "("), None)
    if opening is None:
        return sql

    columns, constraints = [], []
    depth = 0
    start = opening.end()
    for token in tokens:
        symbol = token.group()
        if symbol == "(":
            depth += 1
        elif symbol == ")" and depth:
            depth -= 1
        elif depth == 0 and symbol in {",", ")"}:
            clause = sql[start : token.start()].strip()
            (constraints if TABLE_CONSTRAINT.match(clause) else columns).append(clause)
            if symbol == ")":
                return (
                    sql[: opening.start()].strip(),
                    tuple(sorted(columns)),
                    tuple(constraints),
                    sql[token.end() :].strip(),
                )
            start = token.end()
    return sql


def object_definition(row):
    kind, name, table, sql = row
    if kind == "table" and sql and sql.startswith("CREATE TABLE "):
        sql = table_definition(sql)
    return kind, name, table, sql


def verify_schema(observed, records, runtime, *, reference_backend=None):
    inputs = {
        record["restore_path"]: record["sha256"]
        for record in records
        if record["kind"] == "application" and is_schema_input(record["restore_path"])
    }
    require(
        isinstance(runtime, dict)
        and runtime.get("django") == django.get_version()
        and inputs == trusted_inputs(reference_backend or BACKEND),
        "SCHEMA_VERSION_UNSUPPORTED",
    )
    reference = (
        trusted_reference() if reference_backend is None else trusted_reference(reference_backend)
    )
    require(
        [list(row) for row in observed["migrations"]] == reference["migrations"],
        "MIGRATIONS_MISMATCH",
    )
    managed = {row[1] for row in reference["schema"] if row[0] == "table"}
    expected = {(row[0], row[1]) for row in reference["schema"]}
    objects = [
        object_definition(row)
        for row in observed["objects"]
        if row[2] in managed or (row[0], row[1]) in expected
    ]
    require(
        objects == [object_definition(row) for row in reference["schema"]],
        "SCHEMA_INCOMPATIBLE",
    )


def reference_from_local_migrations():
    from config import settings_base

    settings.configure(
        AUTH_USER_MODEL=settings_base.AUTH_USER_MODEL,
        DATABASES={"default": {**settings_base.DATABASES["default"], "NAME": ":memory:"}},
        DEFAULT_AUTO_FIELD=settings_base.DEFAULT_AUTO_FIELD,
        ENVIRONMENT="test",
        INSTALLED_APPS=settings_base.INSTALLED_APPS,
        JOURNAL_RETENTION=settings_base.JOURNAL_RETENTION,
        USE_TZ=settings_base.USE_TZ,
    )
    django.setup()
    executor = MigrationExecutor(connection)
    executor.migrate(executor.loader.graph.leaf_nodes())
    with connection.cursor() as cursor:
        return {"schema": read_schema(cursor), "migrations": read_migrations(cursor)}


if __name__ == "__main__":
    print(json.dumps(reference_from_local_migrations()))
