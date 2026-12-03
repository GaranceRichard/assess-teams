import sqlite3
from contextlib import closing, contextmanager
from types import SimpleNamespace

import pytest
from django.core import mail
from django.core.management import call_command
from django.db import OperationalError, connections
from django.urls import reverse

from identities.domain.users import Role
from identities.management.commands import send_password_reset_emails
from identities.models import Organization
from identities.password_models import PasswordResetDelivery
from teams.models import Team
from tests.identity_helpers import create_user
from tests.isolation_helpers import session
from tests.managed_user_helpers import csrf_post
from tests.password_helpers import delivered_payload, post

pytestmark = [pytest.mark.integration, pytest.mark.functional]


@pytest.fixture
def file_database(transactional_db, tmp_path):
    path = tmp_path / "connection.sqlite3"
    original = connections["default"]
    original.ensure_connection()
    with closing(sqlite3.connect(path)) as copy:
        original.connection.backup(copy)
    database = type(original)({**original.settings_dict, "NAME": path}, alias="default")
    connections["default"] = database
    try:
        yield database
    finally:
        database.close()
        connections["default"] = original


@contextmanager
def locked_initialization(database, *, release_on_busy):
    database.close()
    refusals = []
    with closing(sqlite3.connect(database.settings_dict["NAME"], isolation_level=None)) as holder:
        holder.execute("BEGIN EXCLUSIVE")

        class ObservedConnection(sqlite3.Connection):
            def execute(self, sql, parameters=()):
                try:
                    return super().execute(sql, parameters)
                except sqlite3.OperationalError as error:
                    if error.sqlite_errorcode == sqlite3.SQLITE_BUSY:
                        refusals.append(sql.strip())
                        if release_on_busy:
                            holder.rollback()
                    raise

        options = database.settings_dict["OPTIONS"]
        database.settings_dict["OPTIONS"] = {
            **options,
            "factory": ObservedConnection,
            "timeout": 0.01,
        }
        try:
            yield refusals
        finally:
            database.close()
            database.settings_dict["OPTIONS"] = options


def test_authenticated_team_creation_survives_busy_initialization(file_database):
    organization = Organization.objects.create(name="Contention")
    admin = create_user("contention-admin", Role.ADMIN)
    organization.users.add(admin)
    client = session(admin)
    url = reverse("team-list", kwargs={"organization_id": organization.pk})

    with locked_initialization(file_database, release_on_busy=True) as refusals:
        response = csrf_post(client, url, {"name": "Contended team", "coach_ids": []})

    assert len(refusals) == 1
    assert response.status_code == 201, response.content
    assert Team.objects.filter(organization=organization, name="Contended team").count() == 1


def test_password_watch_delivers_after_busy_initialization(
    file_database, password_context, monkeypatch
):
    client, user = password_context
    assert post(client, "password-recovery", {"email": user.email}).status_code == 202
    assert PasswordResetDelivery.objects.count() == 1

    def stop_after_pass(_):
        raise KeyboardInterrupt

    monkeypatch.setattr(send_password_reset_emails, "time", SimpleNamespace(sleep=stop_after_pass))
    with (
        locked_initialization(file_database, release_on_busy=True) as refusals,
        pytest.raises(KeyboardInterrupt),
    ):
        call_command("send_password_reset_emails", watch=True)

    assert len(refusals) == 1
    assert [message.to for message in mail.outbox] == [[user.email]]
    assert not PasswordResetDelivery.objects.exists()
    assert post(client, "password-reset", delivered_payload()).status_code == 204


def test_persistent_busy_initialization_surfaces_the_original_error(file_database):
    with (
        locked_initialization(file_database, release_on_busy=False) as refusals,
        pytest.raises(OperationalError) as failure,
    ):
        file_database.ensure_connection()

    assert len(refusals) == 3
    assert failure.value.__cause__.sqlite_errorcode == sqlite3.SQLITE_BUSY
    assert file_database.connection is None
