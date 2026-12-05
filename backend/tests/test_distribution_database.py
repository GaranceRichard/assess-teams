import json

from django.contrib.auth.hashers import check_password

from tests.distribution_database_helpers import installation_fixture, query  # noqa: F401


def test_initialization_preserves_production_settings_and_data(installation, monkeypatch):
    monkeypatch.setenv("DJANGO_SETTINGS_MODULE", "config.settings_development")
    monkeypatch.setenv("DJANGO_SUPERUSER_USERNAME", "unused-external-username")
    installation.run()
    database = installation.database
    assert database.is_file()
    assert query(database, "PRAGMA journal_mode") == [("delete",)]
    assert query(database, "SELECT COUNT(*) FROM django_migrations")[0][0] > 0
    assert query(database, "SELECT COUNT(*) FROM auth_permission")[0][0] > 0
    assert query(database, "SELECT COUNT(*) FROM identities_user") == [(0,)]

    installation.write_bootstrap()
    installation.run(installation.private)
    user = query(
        database,
        "SELECT username, email, password, is_active, is_staff, is_superuser, role "
        "FROM identities_user",
    )
    [(username, email, encoded, active, staff, superuser, role)] = user
    assert (username, email) == (installation.values["username"], installation.values["email"])
    assert (active, staff, superuser, role) == (1, 1, 1, None)
    assert check_password(installation.values["password"], encoded)
    query(database, "INSERT INTO identities_organization(name) VALUES ('Retained organization')")
    before = database.read_bytes()
    installation.private.unlink()
    installation.run(installation.private)
    installation.run()
    assert database.read_bytes() == before
    assert query(database, "SELECT COUNT(*) FROM identities_organization") == [(1,)]


def test_public_command_requires_admission_before_starting_database(
    installation, monkeypatch, capsys
):
    tool = installation.tool
    manifest = "a" * 64
    source = "b" * 40
    admission = installation.private
    admission_digest = "c" * 64
    arguments = [
        "installation_database.py",
        "--configuration",
        str(installation.config),
        "--source",
        source,
        "--manifest-sha256",
        manifest,
        "--runtime-admission",
        str(admission),
        "--runtime-admission-sha256",
        admission_digest,
    ]
    monkeypatch.setattr("sys.argv", arguments)

    def verification(package, manifest_sha256, sha, *, runtime, admission):
        assert package == installation.document["paths"]["releases"] / manifest / "package"
        assert (manifest_sha256, sha) == (manifest, source)
        assert runtime == installation.document["paths"]["runtime"]
        assert admission == (installation.private, admission_digest)
        raise ValueError("I01: precontrole du runtime externe ou du package refuse")

    monkeypatch.setattr(tool, "verify_package", verification)
    assert tool.main() == 1
    result = capsys.readouterr()
    assert "I01" in result.err
    assert not result.out
    assert not installation.database.exists()


def test_public_command_uses_verified_pose_and_protects_bootstrap_output(
    installation, monkeypatch, capsys
):
    tool = installation.tool
    manifest = "d" * 64
    source = "e" * 40
    admission_digest = "f" * 64
    paths = installation.document["paths"]
    release = paths["releases"] / manifest
    monkeypatch.setattr(tool, "verify_package", lambda *args, **kwargs: None)

    def check_pose(location, identity):
        assert location == release
        assert identity == dict(
            sourceCommit=source,
            manifestSha256=manifest,
            runtimeAdmissionSha256=admission_digest,
        )

    monkeypatch.setattr(tool, "check_release", check_pose)
    monkeypatch.setattr(tool, "pending_assets", lambda *args: ["index.html"])
    initialize_database = tool.initialize_database

    def run_installed(backend, dependencies, config, database, python, bootstrap):
        assert backend == release / "package/backend"
        assert dependencies == release / "site-packages"
        assert (config, database, bootstrap) == (
            installation.config,
            installation.database,
            installation.private,
        )
        assert python == paths["runtime"] / "python.exe"
        initialize_database(
            installation.backend,
            installation.dependencies,
            config,
            database,
            installation.python,
            bootstrap,
        )

    monkeypatch.setattr(tool, "initialize_database", run_installed)
    monkeypatch.setattr(
        "sys.argv",
        [
            "installation_database.py",
            "--configuration",
            str(installation.config),
            "--source",
            source,
            "--manifest-sha256",
            manifest,
            "--runtime-admission",
            str(installation.config.parent / "external.json"),
            "--runtime-admission-sha256",
            admission_digest,
            "--bootstrap-superadmin-file",
            str(installation.private),
        ],
    )
    installation.write_bootstrap()
    assert tool.main() == 1
    assert "assets" in capsys.readouterr().err
    assert not installation.database.exists()

    monkeypatch.setattr(tool, "pending_assets", lambda *args: [])
    installation.write_bootstrap(email="private-invalid-address")
    assert tool.main() == 1
    failure = capsys.readouterr()
    assert failure.err.strip() == "REFUS MEP-062: bootstrap Superadmin refuse"
    assert not failure.out
    assert query(installation.database, "SELECT name FROM sqlite_master") == []

    installation.write_bootstrap()
    assert tool.main() == 0
    success = capsys.readouterr()
    assert not success.err
    assert json.loads(success.out) == {
        "sourceCommit": source,
        "manifestSha256": manifest,
        "runtimeAdmissionSha256": admission_digest,
        "status": "initialized",
        "bootstrapRequested": True,
        "targetQualification": "pending",
    }
