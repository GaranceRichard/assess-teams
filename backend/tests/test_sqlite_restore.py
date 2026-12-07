import json
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from tests import sqlite_backup_helpers
from tests.installation_helpers import installation_file
from tests.sqlite_backup_helpers import capture, reseal, rewrite, verify
from tools import sqlite_restore
from tools.sqlite_backup_checks import connect_readonly
from tools.sqlite_backup_files import digest, fingerprint
from tools.sqlite_backup_schema import read_schema

backup_instance = sqlite_backup_helpers.backup_instance
pytestmark = [pytest.mark.functional, pytest.mark.integration]


@pytest.fixture
def recovery(backup_instance, tmp_path):
    external = tmp_path / "source-evidence.txt"
    external.write_text("fictitious required data", "utf-8")
    bundle = capture(backup_instance, extras=[external])
    clone = tmp_path / "clone"
    clone.mkdir()
    configuration = installation_file(clone)
    target = clone / "data" / "assess.sqlite3"
    target.parent.mkdir(mode=0o700)
    application = clone / "releases" / "reference" / "backend"
    document = json.loads(configuration.read_text("utf-8"))
    private = json.loads((bundle / "private-inventory.json").read_text("utf-8"))
    for record in private["files"]:
        kind = record["kind"]
        if kind in {"application", "frontend", "static", "runtime"}:
            root = application if kind == "application" else Path(document["paths"][kind])
            path = root / record["restore_path"].split("/", 1)[1]
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(bundle / record["path"], path)
    for name in ("certificate_file", "private_key_file"):
        Path(document["http"][name]).write_text("separate private test material", "utf-8")
    required = clone / "evidence.txt"
    shutil.copyfile(external, required)
    args = {
        "--bundle": bundle,
        "--point": bundle.name,
        "--expected-manifest-sha256": digest(bundle / "manifest.json"),
        "--configuration": configuration,
        "--application": application,
        "--required-file": required,
        "--isolated-private-destination-confirmed": None,
    }
    return bundle, target, args


def run(args):
    return sqlite_restore.main(
        [
            str(value)
            for flag, argument in args.items()
            for value in ((flag,) if argument is None else (flag, argument))
        ]
    )


def test_restores_the_selected_point_and_reports_verified_bytes(recovery, backup_instance, capsys):
    bundle, target, args = recovery
    source = backup_instance[1]
    with closing(sqlite3.connect(source)) as connection:
        connection.execute("UPDATE identities_organization SET name='After backup'")
        connection.commit()
    source_sha = digest(source)
    assert run(args) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["status"] == "restored"
    assert result["backup_id"] == bundle.name
    assert result["manifest_sha256"] == args["--expected-manifest-sha256"]
    assert result["database_sha256"] == digest(target) == digest(bundle / "database.sqlite3")
    assert result["restore_milliseconds"] >= 0
    assert set(result["phases_milliseconds"]) == {
        "bundle_verification",
        "destination_verification",
        "copy",
        "copy_verification_and_install",
    }
    with closing(connect_readonly(target)) as connection:
        assert connection.execute("SELECT name FROM identities_organization").fetchall() == [
            ("Before backup",)
        ]
    assert digest(source) == source_sha


@pytest.mark.parametrize(
    ("scenario", "code"),
    [
        ("point", "RESTORE_POINT_MISMATCH"),
        ("manifest", "MANIFEST_ALTERED"),
        ("data", "DATABASE_ALTERED"),
        ("schema", "MIGRATIONS_MISMATCH"),
        ("extra-table", "RELEASE_SCHEMA_MISMATCH"),
        ("application", "APPLICATION_VERSION_MISMATCH"),
        ("external", "REQUIRED_FILES_MISMATCH"),
        ("source", "DESTINATION_NOT_ISOLATED"),
        ("existing", "DESTINATION_EXISTS"),
        ("sidecar", "DESTINATION_EXISTS"),
        ("confirmation", "ISOLATED_PRIVATE_DESTINATION_REQUIRED"),
    ],
)
def test_restore_refusals_preserve_existing_data(recovery, backup_instance, scenario, code, capsys):
    bundle, target, args = recovery
    source = backup_instance[1]
    if scenario == "point":
        args["--point"] = "00000000-0000-0000-0000-000000000000"
    elif scenario == "manifest":
        args["--expected-manifest-sha256"] = "0" * 64
    elif scenario == "data":
        (bundle / "database.sqlite3").write_bytes(b"altered")
    elif scenario == "schema":
        with closing(sqlite3.connect(bundle / "database.sqlite3")) as connection:
            connection.execute("DELETE FROM django_migrations WHERE app='teams'")
            connection.commit()
        reseal(bundle)
        args["--expected-manifest-sha256"] = digest(bundle / "manifest.json")
    elif scenario == "extra-table":
        with closing(sqlite3.connect(bundle / "database.sqlite3")) as connection:
            connection.execute("CREATE TABLE unrelated (value TEXT)")
            connection.commit()
            schema_sha = fingerprint(read_schema(connection))
        reseal(bundle)
        manifest = bundle / "manifest.json"
        rewrite(manifest, lambda value: value.update(schema_sha256=schema_sha))
        verify(bundle)
        args["--expected-manifest-sha256"] = digest(manifest)
    elif scenario == "application":
        (args["--application"] / "manage.py").write_text("# different release\n", "utf-8")
    elif scenario == "external":
        args["--required-file"].write_text("different file", "utf-8")
    elif scenario == "source":
        rewrite(
            args["--configuration"],
            lambda doc: doc["paths"].update(backups=str(backup_instance[2])),
        )
    elif scenario == "existing":
        target.write_bytes(b"destination witness")
    elif scenario == "sidecar":
        target.with_name(target.name + "-wal").write_bytes(b"live sidecar witness")
    else:
        del args["--isolated-private-destination-confirmed"]
    source_sha = digest(source)
    witnesses = {path: digest(path) for path in target.parent.iterdir()}
    assert run(args) == 1
    output = capsys.readouterr()
    assert output.err == f"REFUSED {code}\n"
    assert output.out == ""
    assert digest(source) == source_sha
    assert {path: digest(path) for path in target.parent.iterdir()} == witnesses


def test_concurrent_database_creation_is_not_overwritten(recovery, monkeypatch, capsys):
    _, target, args = recovery
    link = sqlite_restore.os.link

    def create_before_link(staged, database):
        database.write_bytes(b"created by another operator")
        return link(staged, database)

    monkeypatch.setattr(sqlite_restore.os, "link", create_before_link)
    assert run(args) == 1
    assert capsys.readouterr().err == "REFUSED DESTINATION_EXISTS\n"
    assert target.read_bytes() == b"created by another operator"
    assert list(target.parent.iterdir()) == [target]
