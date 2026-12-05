"""Read the initialized production database and load the installed worker commands."""

import os
import subprocess
from enum import IntEnum
from pathlib import Path

import django
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import identify_hasher
from django.core.management import get_commands, load_command_class
from django.db import connection, transaction
from initialize_sqlite import migration_plan

WORKERS = {
    "send_pending_notifications": "notifications",
    "send_password_reset_emails": "identities",
    "send_due_evaluation_notifications": "assessments",
    "purge_journals": "journals",
}
PROBE = """
import sys
sys.path[:0] = sys.argv[1:4]
from diagnostic_runtime import inspect_runtime
sys.exit(inspect_runtime(sys.argv[4]))
"""


class RuntimeCheck(IntEnum):
    STARTUP = 20
    MIGRATIONS = 21
    ACCOUNT = 22
    WORKERS = 23


def initial_account_ready():
    candidates = get_user_model().objects.filter(is_superuser=True, is_active=True, is_staff=True)
    for account in candidates:
        if (
            not account.has_usable_password()
            or account.username.strip().casefold() in {"admin", "coach", "viewer"}
            or account.email.strip().casefold().endswith("@assess-teams.local")
        ):
            continue
        try:
            identify_hasher(account.password).decode(account.password)
        except (ValueError, TypeError, IndexError, AssertionError):
            continue
        return True
    return False


def check_worker_commands():
    registered = get_commands()
    for name, application in WORKERS.items():
        if registered.get(name) != application:
            raise ValueError
        command = load_command_class(application, name)
        command.create_parser("manage.py", name).format_help()


def inspect_runtime(expected_database):
    phase = RuntimeCheck.STARTUP
    try:
        django.setup()
        phase = RuntimeCheck.MIGRATIONS
        database = Path(connection.settings_dict["NAME"])
        if database != Path(expected_database) or not database.is_file():
            return phase
        # SQLite refuses writes and does not create a database if the file disappears.
        connection.settings_dict["NAME"] = database.as_uri() + "?mode=ro"
        with transaction.atomic():
            if migration_plan():
                return phase
            phase = RuntimeCheck.ACCOUNT
            if not initial_account_ready():
                return phase
        phase = RuntimeCheck.WORKERS
        check_worker_commands()
    except (Exception, KeyboardInterrupt):
        return phase
    return 0


def check_runtime(backend, dependencies, configuration, database, python):
    environment = dict(
        os.environ,
        ASSESS_CONFIG_FILE=str(configuration),
        DJANGO_SETTINGS_MODULE="config.settings_production",
    )
    if os.name == "nt":
        system = Path(os.environ["SystemRoot"]) / "System32"
        environment["PATH"] = os.pathsep.join((str(python.parent), str(system)))
    try:
        result = subprocess.run(
            [
                str(python),
                "-I",
                "-S",
                "-B",
                "-c",
                PROBE,
                str(backend),
                str(dependencies),
                str(Path(__file__).resolve().parent),
                str(database),
            ],
            cwd=python.parent,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=60,
            check=False,
        )
        return RuntimeCheck(result.returncode) if result.returncode else None
    except (OSError, ValueError, subprocess.TimeoutExpired, KeyboardInterrupt):
        return RuntimeCheck.STARTUP
