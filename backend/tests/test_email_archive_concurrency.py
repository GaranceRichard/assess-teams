import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pytest


@pytest.mark.integration
@pytest.mark.functional
def test_archive_before_and_during_smtp_submission_on_file_sqlite():
    backend = Path(__file__).resolve().parents[1]
    cache = backend / ".cache"
    cache.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="email-archive-", dir=cache) as directory:
        result = subprocess.run(
            [sys.executable, "-m", "tests.test_email_archive_concurrency"],
            cwd=backend,
            env={
                **os.environ,
                "DJANGO_SETTINGS_MODULE": "config.settings_development",
                "EMAIL_ARCHIVE_TEST_DB": str(Path(directory) / "archive.sqlite3"),
            },
            capture_output=True,
            text=True,
            timeout=90,
        )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "before and after SMTP boundary verified" in result.stdout


def exercise_races():
    import django
    from django.conf import settings

    settings.DATABASES["default"]["NAME"] = os.environ["EMAIL_ARCHIVE_TEST_DB"]
    settings.EMAIL_DELIVER_ON_COMMIT = False
    django.setup()

    from django.core.mail.backends.smtp import EmailBackend
    from django.core.mail.message import EmailMessage
    from django.core.management import call_command
    from django.db import connection, connections, transaction

    from assessments.application.schedule_notifications import (
        send_due_notification,
        send_planning_confirmation,
    )
    from journals.models import LogEntry
    from notifications.delivery import (
        deliver_email,
        deliver_pending_emails,
        retry_uncertain_notifications,
    )
    from notifications.models import DeliveryState, EmailNotification
    from teams.models import Team
    from tests.smtp_helpers import smtp_server
    from tests.test_email_smtp import configure_smtp
    from tests.test_notification_logs import schedule_context

    call_command("migrate", verbosity=0)
    schedule = schedule_context(with_assignee=True)
    send_due_notification(schedule)
    send_planning_confirmation(schedule)
    due, confirmation = EmailNotification.objects.order_by("created_at")
    query = EmailNotification.objects.filter(pk=due.pk)
    before = query.values().get()

    def archive_and_poll(rollback):
        try:
            with transaction.atomic():
                Team.objects.filter(pk=schedule.team_id).update(is_active=False)
                transaction.set_rollback(rollback)
            if not rollback:
                assert deliver_pending_emails() == {}
        finally:
            connections.close_all()

    def archive_from_other_connection(*, rollback=False):
        assert not connection.in_atomic_block
        with ThreadPoolExecutor(max_workers=1) as worker:
            worker.submit(archive_and_poll, rollback).result(timeout=10)

    open_connection = EmailBackend.open

    def archive_during_open(backend):
        opened = open_connection(backend)
        assert query.get().state == DeliveryState.SENDING
        archive_from_other_connection()
        return opened

    with smtp_server() as server:
        configure_smtp(settings, server)
        with patch.object(EmailBackend, "open", archive_during_open):
            assert deliver_email(due.pk) == "skipped"
        assert not server.messages
        assert query.values().get() == before
        assert deliver_email(due.pk) == "skipped"

        Team.objects.filter(pk=schedule.team_id).update(is_active=True)
        send_message = EmailMessage.send

        def archive_during_submission(message):
            assert send_message(message) == 1
            archive_from_other_connection()
            raise TimeoutError("simulated lost SMTP acknowledgement")

        with patch.object(EmailMessage, "send", archive_during_submission):
            assert deliver_email(confirmation.pk) == DeliveryState.UNKNOWN
        confirmation.refresh_from_db()
        assert confirmation.error_code == "connection_uncertain" and confirmation.attempts == 1
        assert not confirmation.sent_at
        assert retry_uncertain_notifications(EmailNotification.objects.all()) == 0
        assert deliver_pending_emails() == {}
        assert len(server.messages) == 1
        assert f"Message-ID: <{confirmation.pk}@assess-teams.local>".encode() in server.messages[0]
        assert LogEntry.objects.filter(
            category="unknown", message__contains=confirmation.pk
        ).exists()

        Team.objects.filter(pk=schedule.team_id).update(is_active=True)

        def rollback_during_open(backend):
            opened = open_connection(backend)
            if opened:
                archive_from_other_connection(rollback=True)
            return opened

        def archive_after_acceptance(message):
            accepted = send_message(message)
            archive_from_other_connection()
            return accepted

        with (
            patch.object(EmailBackend, "open", rollback_during_open),
            patch.object(EmailMessage, "send", archive_after_acceptance),
        ):
            assert deliver_email(due.pk) == DeliveryState.SENT
        due.refresh_from_db()
        assert due.sent_at and due.attempts == 1
        assert deliver_email(due.pk) == "skipped"
        assert deliver_pending_emails() == {}
        assert len(server.messages) == 2
        assert f"Message-ID: <{due.pk}@assess-teams.local>".encode() in server.messages[1]
    print("before and after SMTP boundary verified")


if __name__ == "__main__":
    exercise_races()
