"""Production SQLite fixture with the same layout and subprocess as MEP-061/062."""

import json
import os
import secrets
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace

import django
import pytest

from tests.installation_helpers import installation_file

BACKEND = Path(__file__).resolve().parents[1]
DISTRIBUTION = BACKEND.parent / "scripts/distribution"


@pytest.fixture(name="installation")
def installation_fixture(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(DISTRIBUTION))
    import installation_database as tool

    configuration = installation_file(tmp_path)
    document = tool.effective_configuration(configuration)
    for directory in tool.installation_directories(document).values():
        directory.mkdir(parents=True, exist_ok=True)
    database = document["sqlite"]["file"]
    # Tests run the checked-in payload. The bench uses the verified package bytes.
    executable = Path(sys.executable)
    dependencies = Path(django.__file__).parents[1]
    private = tmp_path / "bootstrap.json"
    values = {
        "username": "initial-operator",
        "email": "operator@example.test",
        "password": secrets.token_urlsafe(32),
    }

    def write_bootstrap(**overrides):
        private.write_text(json.dumps(values | overrides), encoding="utf-8")

    def configure_database(code):
        paths = [str(BACKEND), str(dependencies)]
        script = f"import sys; sys.path[:0] = {paths!r}\n"
        result = subprocess.run(
            [str(executable), "-I", "-S", "-B", "-c", script + code],
            env=dict(
                os.environ,
                ASSESS_CONFIG_FILE=str(configuration),
                DJANGO_SETTINGS_MODULE="config.settings_production",
            ),
            check=False,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, result.stderr

    return SimpleNamespace(
        config=configuration,
        database=database,
        document=document,
        backend=BACKEND,
        dependencies=dependencies,
        tool=tool,
        python=executable,
        private=private,
        values=values,
        write_bootstrap=write_bootstrap,
        configure_database=configure_database,
        run=lambda bootstrap=None: tool.initialize_database(
            BACKEND,
            dependencies,
            configuration,
            database,
            executable,
            bootstrap,
        ),
    )


def query(database, sql, parameters=()):
    with closing(sqlite3.connect(database)) as connection, connection:
        return connection.execute(sql, parameters).fetchall()
