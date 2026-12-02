from contextlib import contextmanager
from datetime import date
from unittest.mock import patch

from django.core.mail.backends.smtp import EmailBackend
from django.core.mail.message import EmailMessage
from django.db import connection


def on_worker(action):
    from django.db import connections

    try:
        return action()
    finally:
        connections.close_all()


def await_event(event, message):
    assert event.wait(15), message


def due_context(name):
    from assessments.models import EvaluationSchedule, ScheduleMode
    from tests.taking_helpers import taking_context

    _, coach, admin, run = taking_context(name)
    coach.email = f"{name.lower()}@example.com"
    coach.save(update_fields=["email"])
    today = date(2026, 8, 31)
    schedule = EvaluationSchedule.objects.create(
        team=run.team,
        evaluation=run.evaluation,
        assignee=coach,
        mode=ScheduleMode.MONTHLY,
        first_due_date=today,
        next_due_date=today,
    )
    return schedule, coach, admin, run


def intention(producer, schedule):
    from notifications.models import EmailNotification

    existing = set(EmailNotification.objects.filter(schedule=schedule).values_list("pk", flat=True))
    assert producer(schedule) == 1
    return EmailNotification.objects.filter(schedule=schedule).exclude(pk__in=existing).get()


def snapshot(team_id):
    from assessments.models import EvaluationRun, EvaluationSchedule
    from notifications.models import EmailNotification

    return {
        model._meta.label: list(model.objects.filter(team_id=team_id).order_by("pk").values())
        for model in (EvaluationSchedule, EvaluationRun, EmailNotification)
    }


def assert_message_ids(messages, expected):
    assert len(messages) == len(expected)
    for pk in expected:
        assert (
            sum(f"Message-ID: <{pk}@assess-teams.local>".encode() in row for row in messages) == 1
        )


@contextmanager
def paused_transport(phase, stopped, release):
    if phase in {"archive_first", "generation_first", "rollback"}:
        original = EmailBackend.open

        def opened(backend):
            connected = original(backend)
            if connected:
                assert not connection.in_atomic_block
                stopped.set()
                await_event(release, "release SMTP connection")
            return connected

        with patch.object(EmailBackend, "open", opened):
            yield
    else:
        original = EmailMessage.send

        def sent(message):
            assert not connection.in_atomic_block
            accepted = original(message)
            assert accepted == 1
            stopped.set()
            await_event(release, "release SMTP completion")
            if phase == "uncertain":
                raise TimeoutError("simulated loss of SMTP acknowledgement")
            return accepted

        with patch.object(EmailMessage, "send", sent):
            yield
