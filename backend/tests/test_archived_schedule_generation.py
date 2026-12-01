from datetime import date
from io import StringIO
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.db import IntegrityError
from django.utils import timezone

from assessments.application.expected_evaluations import ensure_expected_evaluation
from assessments.application.schedule_notifications import (
    deliver_due_schedule,
    deliver_due_schedules,
    notify_schedule_created,
)
from assessments.models import (
    EvaluationRun,
    EvaluationRunState,
    EvaluationSchedule,
    EvaluationStatus,
    ScheduleMode,
)
from journals.models import LogEntry
from notifications.models import DeliveryState, EmailNotification
from notifications.queue import enqueue_email
from teams.models import Team
from tests.taking_helpers import client_for, complete, route, save, start, taking_context
from tests.test_evaluation_schedules import planning_context
from tests.test_team_archive import archive
from tests.test_team_detail_integrity import business_state

pytestmark = [pytest.mark.django_db, pytest.mark.functional, pytest.mark.integration]

TODAY = date(2026, 8, 31)
ANCHOR = date(2026, 1, 31)
PAST = date(2026, 4, 30)
FUTURE = date(2026, 9, 30)


@pytest.fixture(autouse=True)
def queued_email(settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.EMAIL_DELIVER_ON_COMMIT = False


def schedule_for(team, evaluation, mode, due, *, assignee=None):
    return EvaluationSchedule.objects.create(
        team=team,
        evaluation=evaluation,
        assignee=assignee or team.coaches.get(),
        mode=mode,
        first_due_date=ANCHOR,
        next_due_date=due,
    )


def snapshot():
    return business_state() | {
        model._meta.label: list(model.objects.order_by("pk").values())
        for model in (EmailNotification, LogEntry)
    }


def test_worker_preserves_archive_with_mixed_calendars_and_history():
    _, team, evaluation = planning_context()
    for mode in ScheduleMode:
        for due in (PAST, TODAY, FUTURE, None):
            schedule = schedule_for(team, evaluation, mode, due)
            if due is None:
                run = ensure_expected_evaluation(schedule)
                run.state = EvaluationRunState.COMPLETED
                run.completed_by = run.assignee
                run.completed_by_name = run.assignee_name
                run.completed_at = timezone.now()
                run.save(
                    update_fields=["state", "completed_by", "completed_by_name", "completed_at"]
                )
            elif due == FUTURE:
                run = ensure_expected_evaluation(schedule)
                run.state = EvaluationRunState.IN_PROGRESS
                run.save(update_fields=["state"])
            elif due == PAST:
                enqueue_email(
                    recipient=schedule.assignee.email,
                    schedule=schedule,
                    schedule_notification=True,
                    subject="Historique",
                    body="Intention antérieure à l’archivage.",
                )

    organization, other_team, old_model = planning_context("Historical")
    departed = schedule_for(other_team, old_model, ScheduleMode.FIXED, TODAY)
    organization.users.remove(departed.assignee)
    old_model.status = EvaluationStatus.ARCHIVED
    old_model.save(update_fields=["status"])
    for archived in (team, other_team):
        archived.is_active = False
        archived.save(update_fields=["is_active"])
    before = snapshot()

    assert deliver_due_schedules(TODAY) == 0
    assert deliver_due_schedules(FUTURE) == 0
    assert snapshot() == before


@pytest.mark.parametrize("due", [PAST, TODAY, FUTURE, None])
def test_after_write_generation_rechecks_an_archived_team(due, monkeypatch):
    _, team, evaluation = planning_context()
    schedule = schedule_for(team, evaluation, ScheduleMode.FIXED, due)
    Team.objects.filter(pk=team.pk).update(is_active=False)
    monkeypatch.setattr(timezone, "localdate", lambda: TODAY)
    before = snapshot()

    notify_schedule_created(schedule.pk)
    assert not deliver_due_schedule(schedule, TODAY)
    assert snapshot() == before


def test_expected_evaluation_refuses_a_stale_active_team():
    _, team, evaluation = planning_context()
    schedule = schedule_for(team, evaluation, ScheduleMode.FIXED, TODAY)
    Team.objects.filter(pk=team.pk).update(is_active=False)

    assert ensure_expected_evaluation(schedule) is None
    assert not schedule.runs.exists()


@pytest.mark.parametrize("mode", list(ScheduleMode))
def test_worker_runs_only_active_schedule_and_remains_idempotent(mode):
    _, active, evaluation = planning_context("Active")
    _, archived, archived_evaluation = planning_context("Archived")
    eligible = schedule_for(active, evaluation, mode, PAST)
    blocked = schedule_for(archived, archived_evaluation, mode, PAST)
    archived.is_active = False
    archived.save(update_fields=["is_active"])

    assert deliver_due_schedules(TODAY) == 1
    assert deliver_due_schedules(TODAY) == 0
    eligible.refresh_from_db()
    blocked.refresh_from_db()
    assert eligible.runs.get().due_date == PAST
    assert eligible.next_due_date == {
        ScheduleMode.MONTHLY: date(2026, 9, 30),
        ScheduleMode.QUARTERLY: date(2026, 10, 31),
    }.get(mode)
    assert blocked.next_due_date == PAST
    assert not blocked.runs.exists()
    intention = EmailNotification.objects.get()
    assert intention.schedule_id == eligible.pk
    assert intention.state == DeliveryState.PENDING


def test_canonical_archive_freezes_generation_and_allows_manual_completion(monkeypatch):
    _, coach, admin, run = taking_context()
    coach.email = "coach@example.com"
    coach.save(update_fields=["email"])
    client = client_for(coach)
    question_id = start(client, run).json()["questions"][0]["question_id"]
    assert save(client, run, question_id, 0).status_code == 204
    schedule_for(run.team, run.evaluation, ScheduleMode.MONTHLY, TODAY, assignee=coach)
    before_archive = snapshot()

    assert archive(client_for(admin), run.team_id).status_code == 204
    after_archive = snapshot()
    for model in (EvaluationSchedule, EvaluationRun, EmailNotification):
        assert after_archive[model._meta.label] == before_archive[model._meta.label]

    monkeypatch.setattr(timezone, "localdate", lambda: TODAY)
    output = StringIO()
    call_command("send_due_evaluation_notifications", stdout=output)
    assert "0 planification(s)" in output.getvalue()
    assert deliver_due_schedules(FUTURE) == 0
    assert snapshot() == after_archive
    assert client.get(route(run)).status_code == 200
    assert start(client, run).json()["questions"][0]["score"] == 0
    assert complete(client, run).status_code == 200


def test_worker_rolls_back_after_calendar_write_without_reporting_success(monkeypatch):
    _, team, evaluation = planning_context()
    schedule_for(team, evaluation, ScheduleMode.MONTHLY, TODAY)
    monkeypatch.setattr(timezone, "localdate", lambda: TODAY)
    before = snapshot()
    original = EvaluationSchedule.save

    def save_then_fail(schedule, *args, **kwargs):
        original(schedule, *args, **kwargs)
        assert schedule.runs.exists()
        assert EmailNotification.objects.filter(schedule=schedule).exists()
        assert schedule.next_due_date == FUTURE
        raise IntegrityError("synthetic failure before commit")

    output = StringIO()
    with (
        patch.object(EvaluationSchedule, "save", save_then_fail),
        pytest.raises(IntegrityError, match="synthetic failure before commit"),
    ):
        call_command("send_due_evaluation_notifications", stdout=output)
    assert output.getvalue() == ""
    assert snapshot() == before
