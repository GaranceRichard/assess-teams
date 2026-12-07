"""Execute the F13 data step in the installed production Django environment."""

from enum import IntEnum
from pathlib import Path
from tempfile import NamedTemporaryFile

import django
from django.conf import settings
from django.core.management import call_command
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor


class Refusal(IntEnum):
    CONFIGURATION = 21
    ACCESS = 22
    COMPATIBILITY = 23
    MIGRATION = 24
    BOOTSTRAP = 25
    COMMIT = 26


def check_write_access(database):
    with NamedTemporaryFile(dir=database.parent, prefix=".assess-init-"):
        pass
    try:
        with database.open("r+b") as stream:
            header = stream.read(20)
    except FileNotFoundError:
        return
    if header and (not header.startswith(b"SQLite format 3\x00") or header[18:20] != b"\x01\x01"):
        # Do not let the production connection change the journal mode of an
        # incompatible database (including a copy prepared in WAL mode).
        raise ValueError("Incompatible SQLite header")


def expected_columns(executor, applied):
    state = executor.loader.project_state(sorted(applied & executor.loader.graph.nodes.keys()))
    return {
        model._meta.db_table: {field.column for field in model._meta.local_concrete_fields}
        for model in state.apps.get_models(include_auto_created=True)
        if model._meta.can_migrate(connection)
    }


def migration_plan():
    executor = MigrationExecutor(connection)
    loader = executor.loader
    applied = set(loader.applied_migrations)
    known = set(loader.disk_migrations)
    for migration in loader.disk_migrations.values():
        known.update(migration.replaces)
    if not applied <= known:
        raise ValueError("Unrecognized applied migration")
    loader.check_consistent_history(connection)
    expected = expected_columns(executor, applied)
    with connection.cursor() as cursor:
        if cursor.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("SQLite integrity check failed")
        if cursor.execute("SELECT 1 FROM sqlite_master WHERE type = 'trigger'").fetchone():
            raise ValueError("Unexpected trigger in application schema")
        actual = set(connection.introspection.table_names(cursor, include_views=True))
        recorder = executor.recorder.Migration._meta.db_table
        if recorder in actual:
            expected[recorder] = {"id", "app", "name", "applied"}
        if set(expected) != actual:
            raise ValueError("Unexpected SQLite tables")
        for table, columns in expected.items():
            description = connection.introspection.get_table_description(cursor, table)
            if {field.name for field in description} != columns:
                raise ValueError("Unexpected SQLite columns")
    connection.check_constraints()
    return executor.migration_plan(loader.graph.leaf_nodes())


def forward_plan():
    plan = migration_plan()
    if any(backwards or not migration.atomic for migration, backwards in plan):
        raise ValueError("Non-forward or non-atomic migration")
    return plan


def check_upgrade(expected_database, snapshot):
    try:
        django.setup()
        database = Path(connection.settings_dict["NAME"])
        if database != Path(expected_database) or not Path(snapshot).is_file():
            return Refusal.CONFIGURATION
        connection.settings_dict["NAME"] = Path(snapshot).as_uri() + "?mode=ro"
        with transaction.atomic():
            forward_plan()
    except (Exception, KeyboardInterrupt):
        return Refusal.COMPATIBILITY
    finally:
        connection.close()
    return 0


def initialize(expected_database, bootstrap, mode=""):
    if mode == "upgrade-plan":
        return check_upgrade(expected_database, bootstrap)
    phase = Refusal.CONFIGURATION
    database_connection_ready = False
    try:
        django.setup()
        database = Path(connection.settings_dict["NAME"])
        database_connection_ready = True
        if database != Path(expected_database):
            return phase
        phase = Refusal.ACCESS
        if mode == "upgrade":
            if bootstrap or not database.is_file():
                return phase
            connection.settings_dict["NAME"] = database.as_uri() + "?mode=rw"
        try:
            check_write_access(database)
        except ValueError:
            return Refusal.COMPATIBILITY
        # SQLite's schema editor needs foreign keys disabled before entering
        # the transaction. Explicit checks keep DDL and data rollback-safe.
        with connection.constraint_checks_disabled(), transaction.atomic():
            phase = Refusal.COMPATIBILITY
            plan = forward_plan()
            phase = Refusal.MIGRATION
            call_command("migrate", interactive=False, verbosity=0)
            if plan and migration_plan():
                raise ValueError("Pending migrations after initialization")
            if bootstrap:
                phase = Refusal.BOOTSTRAP
                from initial_superadmin import ensure_superadmin

                ensure_superadmin(Path(bootstrap), settings)
            phase = Refusal.COMMIT
            connection.check_constraints()
    except (Exception, KeyboardInterrupt):
        # Paths, SQL, values and child tracebacks are private.
        return phase
    finally:
        if database_connection_ready:
            connection.close()
    return 0
