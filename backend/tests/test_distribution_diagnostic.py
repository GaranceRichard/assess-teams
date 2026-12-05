import json

import pytest

from tests.distribution_database_helpers import installation_fixture  # noqa: F401


@pytest.fixture
def command(installation, monkeypatch):
    import installation_diagnostic as tool

    document = installation.document
    for key in ("certificate_file", "private_key_file"):
        document["http"][key].touch()
    identity = {
        "sourceCommit": "a" * 40,
        "manifestSha256": "b" * 64,
        "runtimeAdmissionSha256": "c" * 64,
    }
    args = [
        "installation_diagnostic.py",
        "--configuration",
        str(installation.config),
        "--source",
        identity["sourceCommit"],
        "--manifest-sha256",
        identity["manifestSha256"],
        "--runtime-admission",
        str(installation.private),
        "--runtime-admission-sha256",
        identity["runtimeAdmissionSha256"],
    ]
    monkeypatch.setattr("sys.argv", args)
    return tool, identity, args


def test_diagnostic_uses_configured_release_and_checks_its_surfaces(
    installation, command, monkeypatch, capsys
):
    tool, identity, _ = command
    paths = installation.document["paths"]
    release = paths["releases"] / identity["manifestSha256"]
    observed = []

    def admit(package, manifest, source, *, runtime, admission):
        assert package == release / "package"
        assert manifest == identity["manifestSha256"]
        assert source == identity["sourceCommit"]
        assert runtime == paths["runtime"]
        assert admission == (installation.private, identity["runtimeAdmissionSha256"])
        observed.append("admission")

    def check_components(candidate, expected, receipts):
        assert (candidate, expected, receipts) == (release, identity, paths)
        observed.append("components")

    def check_runtime(backend, dependencies, configuration, database, executable):
        assert backend == release / "package/backend"
        assert dependencies == release / "site-packages"
        assert (configuration, database) == (installation.config, installation.database)
        assert executable == paths["runtime"] / "python.exe"
        observed.append("runtime")

    monkeypatch.setattr(tool, "verify_package", admit)
    monkeypatch.setattr(tool, "check_components", check_components)
    monkeypatch.setattr(tool, "check_runtime", check_runtime)
    monkeypatch.setattr(tool, "check_health", lambda probe: observed.append("health"))
    monkeypatch.setattr(tool, "check_schema", lambda probe: observed.append("schema"))
    monkeypatch.setattr(tool, "check_frontend", lambda *args: observed.append("frontend"))
    monkeypatch.setattr(tool, "check_static", lambda *args: observed.append("static"))
    assert tool.main() == 0
    result = capsys.readouterr()
    report = json.loads(result.out)
    assert observed == [
        "admission",
        "components",
        "runtime",
        "health",
        "schema",
        "frontend",
        "static",
    ]
    assert report["status"] == "passed"
    assert report["version"] == identity
    assert report["targetQualification"] == "pending"
    assert report["configuration"] == {
        "contractVersion": 1,
        "transport": "https",
        "trustedProxyCount": 1,
        "databaseEngine": "sqlite",
        "deliveryIntervalSeconds": 60,
        "smtpAuthenticated": False,
    }
    assert str(installation.config.parent) not in result.out
    assert "assess.example" not in result.out
    assert not result.err


@pytest.mark.parametrize(
    "boundary,code",
    [
        ("configuration", 10),
        ("admission", 11),
        ("components", 12),
        ("health", 30),
        ("schema", 31),
        ("frontend", 32),
        ("static", 33),
    ],
)
def test_cli_failures_never_echo_private_input(
    installation, command, monkeypatch, capsys, boundary, code
):
    tool, _, _ = command
    operations = {
        "configuration": "prepared_configuration",
        "admission": "verify_package",
        "components": "check_components",
        "health": "check_health",
        "schema": "check_schema",
        "frontend": "check_frontend",
        "static": "check_static",
    }
    for name in tuple(operations.values())[1:]:
        monkeypatch.setattr(tool, name, lambda *args, **kwargs: None)

    def fail(*args, **kwargs):
        raise ValueError(installation.values["password"])

    monkeypatch.setattr(tool, "check_runtime", lambda *args: None)
    monkeypatch.setattr(tool, operations[boundary], fail)
    assert tool.main() == code
    result = capsys.readouterr()
    assert installation.values["password"] not in result.out + result.err
    report = json.loads(result.out)
    assert report["status"] == "failed"
    assert any(check.get("code") == code and check["action"] for check in report["checks"])
    assert not result.err


def test_invalid_command_line_does_not_print_argument(command, installation, capsys):
    tool, _, args = command
    args.append(installation.values["password"])
    with pytest.raises(SystemExit) as error:
        tool.main()
    assert error.value.code == 2
    result = capsys.readouterr()
    assert installation.values["password"] not in result.out + result.err
