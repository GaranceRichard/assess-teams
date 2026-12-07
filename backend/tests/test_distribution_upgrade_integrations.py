import shutil

import pytest

from tests.distribution_database_helpers import installation_fixture, query  # noqa: F401
from tests.installation_helpers import private_file

MIGRATION = """
from django.db import migrations

def add_example(apps, editor):
    Organization = apps.get_model("identities", "Organization")
    Organization.objects.create(name="upgrade-migration-example")
    {failure}

class Migration(migrations.Migration):
    dependencies = [("identities", "0008_passwordresetdelivery_error_code_and_more")]
    operations = [migrations.RunPython(add_example, migrations.RunPython.noop)]
"""


@pytest.fixture
def releases(installation, tmp_path):
    paths = installation.document["paths"]
    paths["backups"].chmod(0o700)
    for asset in ("frontend", "static", "runtime"):
        paths[asset].mkdir(parents=True, exist_ok=True)
        (paths[asset] / "asset.txt").write_text(asset, encoding="utf-8")
    for name in ("reference.crt", "reference.key"):
        private_file(installation.config, name).write_text(name, encoding="utf-8")

    control = tmp_path / "control"
    (control / "frontend").mkdir(parents=True)
    for name in ("cycle.json", "frontend/caddy.json"):
        (control / name).write_text("{}", encoding="utf-8")
    previous, candidate = (paths["releases"] / name for name in ("previous", "candidate"))
    ignored = shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache", ".ruff_cache")
    for release in (previous, candidate):
        shutil.copytree(installation.backend, release / "package/backend", ignore=ignored)

    installation.write_bootstrap()
    installation.run(installation.private)
    query(
        installation.database,
        "INSERT INTO identities_organization (name) VALUES (?)",
        ("existing-organization",),
    )
    return previous, candidate, control


@pytest.fixture
def installed_runner(installation):
    import upgrade_release

    # Installed wheels are covered on the independent runtime bench. This
    # subprocess uses the test environment's real Django and SQLite libraries.
    def run(release, python, configuration, script, *args, **kwargs):
        entry = f"sys.path[1] = {str(installation.dependencies)!r}\n"
        return upgrade_release.run_installed(
            release, python, configuration, entry + script, *args, **kwargs
        )

    return run


def execute_backup(installation, previous, control, monkeypatch, installed_runner):
    import upgrade_backup

    monkeypatch.setattr(upgrade_backup, "run_installed", installed_runner)
    receipt = upgrade_backup.capture(
        previous, installation.python, installation.config, control, []
    )
    snapshot = upgrade_backup.verify(
        previous,
        installation.python,
        installation.config,
        installation.document["paths"]["backups"],
        receipt,
    )
    return receipt, snapshot


@pytest.mark.integration
@pytest.mark.parametrize("failure", [False, True])
def test_real_verified_backup_and_atomic_forward_migration(
    installation, releases, monkeypatch, failure, installed_runner
):
    from upgrade_backup import verify

    previous, candidate, control = releases
    before = installation.database.read_bytes()
    original_configuration = installation.config.read_bytes()
    receipt, snapshot = execute_backup(
        installation, previous, control, monkeypatch, installed_runner
    )
    backend = candidate / "package/backend"
    migration = backend / "identities/migrations/0009_upgrade_example.py"
    migration.write_text(
        MIGRATION.format(
            failure="raise ValueError('test migration failure')" if failure else "pass"
        ),
        encoding="utf-8",
    )

    def initialize(mode, source=None):
        installation.tool.initialize_database(
            backend,
            installation.dependencies,
            installation.config,
            installation.database,
            installation.python,
            source,
            mode=mode,
        )

    initialize("upgrade-plan", snapshot)
    assert installation.database.read_bytes() == before
    if failure:
        with pytest.raises(ValueError, match="migrations SQLite interrompues"):
            initialize("upgrade")
        assert installation.database.read_bytes() == before
    else:
        initialize("upgrade")
        assert query(
            installation.database,
            "SELECT name FROM identities_organization WHERE name LIKE 'upgrade-migration-%'",
        ) == [("upgrade-migration-example",)]
    assert query(
        installation.database,
        "SELECT name FROM identities_organization WHERE name = 'existing-organization'",
    ) == [("existing-organization",)]
    assert installation.config.read_bytes() == original_configuration
    assert query(snapshot, "SELECT name FROM identities_organization") == [
        ("existing-organization",)
    ]
    assert (
        verify(
            previous,
            installation.python,
            installation.config,
            installation.document["paths"]["backups"],
            receipt,
        )
        == snapshot
    )
    snapshot.write_bytes(b"invalid SQLite backup")
    with pytest.raises(ValueError, match="isolated-operation"):
        verify(
            previous,
            installation.python,
            installation.config,
            installation.document["paths"]["backups"],
            receipt,
        )


@pytest.mark.integration
def test_collectstatic_stages_assets_without_changing_live_settings(
    installation, releases, tmp_path, monkeypatch, installed_runner
):
    import upgrade_assets

    monkeypatch.setattr(upgrade_assets, "run_installed", installed_runner)
    _, candidate, _ = releases
    swagger = candidate / "package/web/static/swagger-ui"
    swagger.mkdir(parents=True)
    (swagger / "NOTICE").write_text("fixture", encoding="utf-8")
    stage = upgrade_assets.collect(
        candidate,
        installation.python,
        installation.config,
        installation.document,
        tmp_path / "staged-static",
    )
    assert (stage / "admin/css/base.css").is_file()
    assert (stage / "swagger-ui/NOTICE").read_text() == "fixture"
    assert not (installation.document["paths"]["static"] / "admin").exists()
