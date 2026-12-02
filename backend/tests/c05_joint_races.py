from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch

import pytest
from django.conf import settings
from django.db import IntegrityError, connection, transaction

from assessments.application import schedule_notifications as planning
from notifications.delivery import (
    deliver_email,
    deliver_pending_emails,
    retry_uncertain_notifications,
)
from notifications.models import DeliveryState, EmailNotification
from tests.c05_joint_fixtures import (
    assert_message_ids,
    await_event,
    due_context,
    intention,
    on_worker,
    paused_transport,
    snapshot,
)
from tests.smtp_helpers import smtp_server
from tests.taking_helpers import client_for
from tests.test_email_smtp import configure_smtp
from tests.test_team_archive import archive


def archive_wins(pool, schedule, client):
    archived_in_transaction = Event()
    release_archive = Event()
    generator_attempted = Event()

    def archive_and_hold():
        with transaction.atomic():
            response = archive(client, schedule.team_id)
            assert response.status_code == 204
            archived_in_transaction.set()
            await_event(release_archive, "release archive transaction")
        return response.status_code

    def attempt_generator():
        def observe(execute, sql, params, many, context):
            if sql.upper().startswith("UPDATE") and "assessments_evaluationschedule" in sql:
                generator_attempted.set()
            return execute(sql, params, many, context)

        with connection.execute_wrapper(observe):
            return planning.deliver_due_schedule(schedule, schedule.next_due_date)

    archive_job = pool.submit(on_worker, archive_and_hold)
    try:
        await_event(archived_in_transaction, "archive written inside transaction")
        generation_job = pool.submit(on_worker, attempt_generator)
        await_event(generator_attempted, "generation attempted its lock")
    finally:
        release_archive.set()
    assert archive_job.result(timeout=15) == 204
    assert generation_job.result(timeout=15) is False


def generator_wins(pool, schedule, client, phase):
    generated_in_transaction = Event()
    archive_runnable = Event()
    release_generation = Event()
    release_archive = Event()
    original = planning.send_due_notification

    def enqueue(loaded):
        count = original(loaded)
        assert connection.in_atomic_block and count == 1
        generated_in_transaction.set()
        await_event(release_generation, "release generation transaction")
        if phase == "rollback":
            raise IntegrityError("rollback requested after queue write")
        return count

    def archive_selected():
        archive_runnable.set()
        await_event(release_archive, "release archive after generation commit")
        return archive(client, schedule.team_id).status_code

    with patch.object(planning, "send_due_notification", enqueue):
        generation_job = pool.submit(
            on_worker, lambda: planning.deliver_due_schedule(schedule, schedule.next_due_date)
        )
        try:
            await_event(generated_in_transaction, "generation wrote its intention under lock")
            archive_job = pool.submit(on_worker, archive_selected)
            await_event(archive_runnable, "archive operation selected")
            release_generation.set()
            if phase == "rollback":
                with pytest.raises(IntegrityError, match="rollback requested"):
                    generation_job.result(timeout=15)
            else:
                assert generation_job.result(timeout=15) is True
        finally:
            release_generation.set()
            release_archive.set()
        assert archive_job.result(timeout=15) == 204


def race(phase):
    schedule, _, admin, _ = due_context("Race")
    intent = intention(planning.send_planning_confirmation, schedule)
    snapshot_before = snapshot(schedule.team_id)
    due_date = schedule.next_due_date
    client = client_for(admin)
    transport_stopped = Event()
    release_transport = Event()

    with smtp_server() as server:
        configure_smtp(settings, server)
        with (
            ThreadPoolExecutor(max_workers=3) as pool,
            paused_transport(phase, transport_stopped, release_transport),
        ):
            dispatch = pool.submit(on_worker, lambda: deliver_email(intent.pk))
            try:
                await_event(transport_stopped, "claimed intention reached the SMTP boundary")
                intent.refresh_from_db()
                assert intent.state == DeliveryState.SENDING and intent.attempts == 1
                if phase == "archive_first":
                    archive_wins(pool, schedule, client)
                else:
                    generator_wins(pool, schedule, client, phase)
            finally:
                release_transport.set()
            assert (
                dispatch.result(timeout=15)
                == {
                    "archive_first": "skipped",
                    "generation_first": "skipped",
                    "rollback": "skipped",
                    "accepted": DeliveryState.SENT,
                    "uncertain": DeliveryState.UNKNOWN,
                }[phase]
            )

        intent.refresh_from_db()
        if phase in {"archive_first", "rollback"}:
            assert snapshot(schedule.team_id) == snapshot_before
        else:
            assert schedule.runs.get().due_date == due_date
            schedule.refresh_from_db()
            assert schedule.next_due_date > due_date
            newly_generated = (
                EmailNotification.objects.filter(schedule=schedule).exclude(pk=intent.pk).get()
            )
            assert newly_generated.state == DeliveryState.PENDING and newly_generated.attempts == 0
        if phase == "generation_first":
            before_intent = snapshot_before["notifications.EmailNotification"][0]
            assert EmailNotification.objects.filter(pk=intent.pk).values().get() == before_intent
        if phase == "accepted":
            assert intent.sent_at and intent.attempts == 1
        elif phase == "uncertain":
            assert not intent.sent_at and intent.error_code == "connection_uncertain"
        assert_message_ids(
            server.messages, [intent.pk] if phase in {"accepted", "uncertain"} else []
        )

        preserved = snapshot(schedule.team_id)
        assert planning.deliver_due_schedules(due_date) == 0
        assert (
            retry_uncertain_notifications(
                EmailNotification.objects.filter(team_id=schedule.team_id)
            )
            == 0
        )
        assert deliver_pending_emails() == {}
        assert deliver_pending_emails() == {}
        assert snapshot(schedule.team_id) == preserved
