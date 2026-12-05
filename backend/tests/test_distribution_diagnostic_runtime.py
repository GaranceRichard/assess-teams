import pytest

from tests.distribution_database_helpers import installation_fixture, query  # noqa: F401


def runtime_check(installation):
    from diagnostic_runtime import check_runtime

    return check_runtime(
        installation.backend,
        installation.dependencies,
        installation.config,
        installation.database,
        installation.python,
    )


def test_diagnostic_checks_real_migrations_and_explicit_superadmin_without_writes(installation):
    from diagnostic_runtime import RuntimeCheck

    assert runtime_check(installation) == RuntimeCheck.MIGRATIONS
    assert not installation.database.exists()

    installation.configure_database("""
import django
django.setup()
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
MigrationExecutor(connection).migrate([('identities', '0001_initial')])
""")
    before = installation.database.read_bytes()
    assert runtime_check(installation) == RuntimeCheck.MIGRATIONS
    assert installation.database.read_bytes() == before

    installation.run()
    assert runtime_check(installation) == RuntimeCheck.ACCOUNT
    installation.write_bootstrap()
    installation.run(installation.private)
    installation.private.unlink()
    before = installation.database.read_bytes()
    assert runtime_check(installation) is None
    assert installation.database.read_bytes() == before

    query(installation.database, "UPDATE identities_user SET password = ?", ("pbkdf2_sha256",))
    assert runtime_check(installation) == RuntimeCheck.ACCOUNT
    query(installation.database, "ALTER TABLE identities_user DROP COLUMN first_name")
    assert runtime_check(installation) == RuntimeCheck.MIGRATIONS


def test_worker_check_refuses_a_missing_production_command(installation, monkeypatch):
    import diagnostic_runtime as tool

    tool.check_worker_commands()
    commands = tool.get_commands().copy()
    del commands["send_pending_notifications"]
    monkeypatch.setattr(tool, "get_commands", lambda: commands)
    with pytest.raises(ValueError):
        tool.check_worker_commands()
