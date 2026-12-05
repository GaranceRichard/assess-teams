import os
import stat

import pytest

from development_data.management.commands.seed_development_users import DEVELOPMENT_CREDENTIAL
from tests.distribution_database_helpers import installation_fixture, query  # noqa: F401

HISTORICAL_CONFLICT = """
import django
django.setup()
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
executor = MigrationExecutor(connection)
target = [("identities", "0002_organization")]
state = executor.migrate(target)
User = state.apps.get_model("identities", "User")
Organization = state.apps.get_model("identities", "Organization")
operator = User.objects.create(username="private-migration-identity", role="Admin")
for name in ("first", "second"):
    Organization.objects.create(name=name).users.add(operator)
"""


def test_failed_existing_migration_rolls_back_and_can_resume(installation):
    installation.configure_database(HISTORICAL_CONFLICT)
    before = installation.database.read_bytes()
    installation.write_bootstrap()
    with pytest.raises(ValueError, match="^migrations SQLite interrompues ou incompletes$"):
        installation.run(installation.private)
    assert installation.database.read_bytes() == before
    assert query(installation.database, "SELECT COUNT(*) FROM identities_organization_users") == [
        (2,)
    ]
    query(
        installation.database,
        "DELETE FROM identities_organization_users WHERE organization_id = 2",
    )
    installation.run(installation.private)
    assert query(installation.database, "SELECT COUNT(*) FROM identities_user") == [(2,)]
    assert query(installation.database, "SELECT COUNT(*) FROM identities_organization_users") == [
        (1,)
    ]


@pytest.mark.parametrize("alteration", ["foreign", "future", "column", "non_sqlite", "wal"])
def test_incompatible_database_is_preserved(installation, alteration):
    database = installation.database
    if alteration == "foreign":
        query(database, "CREATE TABLE other_application (value TEXT)")
        query(database, "INSERT INTO other_application VALUES ('preserved')")
    elif alteration == "non_sqlite":
        database.write_bytes(b"Existing non-SQLite content")
    elif alteration == "wal":
        query(database, "PRAGMA journal_mode=WAL")
        query(database, "CREATE TABLE incompatible (value TEXT)")
    else:
        installation.run()
        if alteration == "future":
            query(
                database,
                "INSERT INTO django_migrations(app, name, applied) "
                "VALUES ('identities', '9999_future', '2026-12-04 00:00:00')",
            )
        else:
            query(database, "ALTER TABLE identities_organization ADD COLUMN unexpected TEXT")
    before = database.read_bytes()
    with pytest.raises(ValueError, match="base ou historique SQLite incompatible"):
        installation.run()
    assert database.read_bytes() == before


def test_read_only_initialized_database_is_refused(installation):
    installation.run()
    database = installation.database
    before = database.read_bytes()
    mode = database.stat().st_mode
    database.chmod(stat.S_IREAD)
    try:
        if os.access(database, os.W_OK):
            pytest.skip("Test identity can write a read-only file")
        with pytest.raises(ValueError, match="inaccessible en ecriture"):
            installation.run()
        assert database.read_bytes() == before
    finally:
        database.chmod(mode)


@pytest.mark.parametrize(
    "values",
    [
        {"username": "Admin"},
        {"email": "admin.dev@assess-teams.local"},
        {"password": DEVELOPMENT_CREDENTIAL},
    ],
)
def test_development_bootstrap_values_are_refused_without_partial_initialization(
    installation, values
):
    installation.write_bootstrap(**values)
    with pytest.raises(ValueError, match="bootstrap Superadmin refuse"):
        installation.run(installation.private)
    assert query(installation.database, "SELECT name FROM sqlite_master") == []


def test_inactive_superadmin_is_preserved_without_creating_another(installation):
    installation.write_bootstrap()
    installation.run(installation.private)
    query(installation.database, "UPDATE identities_user SET is_active = 0")
    before = installation.database.read_bytes()
    with pytest.raises(ValueError, match="bootstrap Superadmin refuse"):
        installation.run(installation.private)
    assert installation.database.read_bytes() == before
