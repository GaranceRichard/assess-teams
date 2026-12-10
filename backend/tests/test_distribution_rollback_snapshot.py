import json
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest

from tests import sqlite_backup_helpers
from tests.distribution_database_helpers import DISTRIBUTION
from tests.installation_helpers import installation_file
from tests.sqlite_backup_helpers import capture, reseal, rewrite
from tools.sqlite_backup_files import digest, fingerprint
from tools.sqlite_backup_schema import read_schema

backup_instance = sqlite_backup_helpers.backup_instance
pytestmark = [pytest.mark.functional, pytest.mark.integration]


@pytest.fixture
def rollback_point(monkeypatch, backup_instance, tmp_path):
    monkeypatch.syspath_prepend(str(DISTRIBUTION))
    from installation_plan import effective_configuration

    original, source_db, _ = backup_instance
    source = effective_configuration(original)
    historical = source["paths"]["releases"] / "previous"
    historical.mkdir(parents=True, exist_ok=True)
    (historical / "recovery-required.txt").write_text("earlier release", encoding="utf-8")
    state = tmp_path / "source-control"
    (state / "frontend").mkdir(parents=True)
    caddy = state / "frontend/caddy.json"
    caddy.write_text("{}", encoding="utf-8")
    plan = state / "cycle.json"
    previous = {"manifestSha256": "a" * 64, "sourceCommit": "b" * 40}
    plan.write_text(
        json.dumps(
            {
                "identity": previous,
                "release": str(historical),
                "configuration": str(original),
                "configurationSha256": digest(original),
                "frontendSha256": digest(caddy),
            }
        ),
        encoding="utf-8",
    )
    original_external = tmp_path / "external-original.txt"
    original_external.write_text("before update", encoding="utf-8")
    bundle = capture(
        backup_instance,
        extras=[historical / "recovery-required.txt", plan, caddy, original_external],
    )

    clone = tmp_path / "isolated"
    clone.mkdir()
    configuration = installation_file(clone)
    writable = json.loads(configuration.read_text(encoding="utf-8"))
    document = json.loads(original.read_text(encoding="utf-8"))
    for key in ("smtp", "services", "backups", "journals"):
        writable[key] = document[key]
    writable["http"] = {
        **document["http"],
        **{
            key: writable["http"][key] for key in ("origin", "certificate_file", "private_key_file")
        },
    }
    runtime = writable["paths"]["runtime"] = str(source["paths"]["runtime"])
    configuration.write_text(json.dumps(writable), encoding="utf-8")
    target = clone / "data/assess.sqlite3"
    target.parent.mkdir(mode=0o700)
    release = clone / "releases/before"
    application = release / "package/backend"
    private = json.loads((bundle / "private-inventory.json").read_text(encoding="utf-8"))
    for record in private["files"]:
        kind = record["kind"]
        if kind in {"application", "frontend", "static"}:
            root = application if kind == "application" else Path(writable["paths"][kind])
            path = root / record["restore_path"].split("/", 1)[1]
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(bundle / record["path"], path)
    shutil.copyfile(historical / "recovery-required.txt", release / "recovery-required.txt")
    external = clone / "external.txt"
    shutil.copyfile(original_external, external)
    for key in ("certificate_file", "private_key_file"):
        Path(writable["http"][key]).write_text("isolated fixture", encoding="utf-8")
    options = {
        "source_configuration": str(original),
        "runtime": runtime,
        "previous": previous,
        "required": [str(external)],
        "point": bundle.name,
        "manifest": digest(bundle / "manifest.json"),
    }
    return bundle, configuration, application, state, release, options, source_db, target


def test_restores_point_against_previous_release_using_one_runtime(rollback_point):
    from rollback_snapshot import install_snapshot

    bundle, configuration, application, state, release, options, source, target = rollback_point
    with closing(sqlite3.connect(source)) as connection, connection:
        connection.execute("UPDATE identities_organization SET name='After upgrade'")
    source_sha = digest(source)
    report = install_snapshot(bundle, configuration, application, state, release, options)
    assert report["status"] == "restored"
    assert digest(target) == digest(bundle / "database.sqlite3")
    with closing(sqlite3.connect(target)) as connection:
        assert connection.execute("SELECT name FROM identities_organization").fetchall() == [
            ("Before backup",)
        ]
    assert digest(source) == source_sha


@pytest.mark.parametrize(
    "scenario", ["incompatible-schema", "altered-lot", "wrong-release", "configuration"]
)
def test_invalid_rollback_points_do_not_create_a_database(rollback_point, scenario):
    from rollback_snapshot import install_snapshot

    from tools.sqlite_backup_files import BackupError

    bundle, configuration, application, state, release, options, source, target = rollback_point
    if scenario == "incompatible-schema":
        with closing(sqlite3.connect(bundle / "database.sqlite3")) as connection, connection:
            connection.execute("CREATE TABLE unexpected (name TEXT)")
            schema = fingerprint(read_schema(connection))
        reseal(bundle)
        manifest = bundle / "manifest.json"
        rewrite(manifest, lambda value: value.update(schema_sha256=schema))
        options["manifest"] = digest(manifest)
        expected = "RELEASE_SCHEMA_MISMATCH"
    elif scenario == "altered-lot":
        (bundle / "database.sqlite3").write_bytes(b"modified")
        expected = "DATABASE_ALTERED"
    elif scenario == "wrong-release":
        options["previous"] = {"sourceCommit": "c" * 40}
        expected = "previous-cycle-identity"
    elif scenario == "installed-file":
        (release / "recovery-required.txt").write_text("different file", encoding="utf-8")
        expected = "REQUIRED_FILES_MISMATCH"
    else:
        rewrite(configuration, lambda value: value["services"].update(due_time="03:00"))
        expected = "configuration-incompatible"
    source_sha = digest(source)
    with pytest.raises((BackupError, ValueError), match=expected):
        install_snapshot(bundle, configuration, application, state, release, options)
    assert digest(source) == source_sha
    assert not target.exists()


def test_snapshot_entry_imports_with_only_the_private_standard_library():
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-B",
            "-c",
            "import sys; sys.path.insert(0, sys.argv[1]); import rollback_snapshot",
            str(DISTRIBUTION),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=15,
    )
    assert result.returncode == 0, result.stderr
