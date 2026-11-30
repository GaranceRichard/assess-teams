"""NC01: a well-formed SQLite file can still have an incompatible application schema."""

import json
import sqlite3
from contextlib import closing

import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from tests import sqlite_backup_helpers
from tests.sqlite_backup_helpers import capture, reseal, rewrite, verify
from tools.sqlite_backup_files import BackupError, digest, fingerprint
from tools.sqlite_backup_manifest import application_version

backup_instance = sqlite_backup_helpers.backup_instance
pytestmark = [pytest.mark.functional, pytest.mark.integration]


def damage_schema(path, sql):
    with closing(sqlite3.connect(path)) as connection:
        connection.execute(sql)
        connection.commit()
        assert connection.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        assert connection.execute(
            "SELECT name FROM django_migrations WHERE app='sessions'"
        ).fetchall() == [("0001_initial",)]
        return fingerprint(
            connection.execute(
                "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
            ).fetchall()
        )


def test_create_refuses_migrated_source_missing_a_table(backup_instance):
    _, source, destination = backup_instance
    damage_schema(source, "DROP TABLE django_session")
    before = digest(source)

    with pytest.raises(BackupError, match="^SCHEMA_INCOMPATIBLE$"):
        capture(backup_instance)

    assert digest(source) == before
    assert all(path.name.startswith(".incomplete-") for path in destination.iterdir())


@pytest.mark.parametrize(
    "sql",
    [
        "DROP TABLE django_session",
        "ALTER TABLE django_session ADD COLUMN incompatible TEXT",
        "DROP INDEX django_session_expire_date_a5c62663",
    ],
)
def test_verify_refuses_incompatible_schema_even_when_rehashed(backup_instance, sql):
    bundle = capture(backup_instance)
    before = digest(backup_instance[1])
    observed = damage_schema(bundle / "database.sqlite3", sql)
    reseal(bundle)
    rewrite(bundle / "manifest.json", lambda manifest: manifest.update(schema_sha256=observed))

    with pytest.raises(BackupError, match="^SCHEMA_INCOMPATIBLE$"):
        verify(bundle)

    assert digest(backup_instance[1]) == before


def test_verify_refuses_unrecognized_schema_inputs(backup_instance):
    bundle = capture(backup_instance)
    rewrite(
        bundle / "private-inventory.json",
        lambda inventory: inventory["runtime"].update(django="0.0.0"),
    )
    reseal(bundle)

    with pytest.raises(BackupError, match="^SCHEMA_VERSION_UNSUPPORTED$"):
        verify(bundle)


def test_verify_refuses_unknown_saved_model_even_when_rehashed(backup_instance):
    bundle = capture(backup_instance)
    inventory_path = bundle / "private-inventory.json"
    inventory = json.loads(inventory_path.read_text("utf-8"))
    record = next(
        item for item in inventory["files"] if item["restore_path"] == "application/teams/models.py"
    )
    model = bundle / record["path"]
    with model.open("ab") as stream:
        stream.write(b"\n# Fictitious incompatible application version\n")
    record["sha256"] = digest(model)
    record["size"] = model.stat().st_size
    inventory_path.write_text(json.dumps(inventory), encoding="utf-8")
    reseal(bundle)
    rewrite(
        bundle / "manifest.json",
        lambda manifest: manifest.update(
            application_sha256=application_version(inventory["files"])
        ),
    )

    with pytest.raises(BackupError, match="^SCHEMA_VERSION_UNSUPPORTED$"):
        verify(bundle)


def test_capture_accepts_schema_after_historical_journal_migration(backup_instance):
    _, source, _ = backup_instance
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    executor.migrate([("journals", "0010_journalpurgerun")])
    MigrationExecutor(connection).migrate(latest)
    with closing(sqlite3.connect(source)) as snapshot:
        connection.connection.backup(snapshot)
        columns = [row[1] for row in snapshot.execute("PRAGMA table_info(journals_logentry)")]
    assert columns.index("source") < columns.index("evaluation_id")
    before = digest(source)

    bundle = capture(backup_instance)

    assert verify(bundle)["backup_id"] == bundle.name
    assert digest(source) == before
