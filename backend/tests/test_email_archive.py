from datetime import timedelta

import pytest
from django.core import mail
from django.utils import timezone

from assessments.application.schedule_notifications import (
    send_due_notification,
    send_planning_confirmation,
)
from assessments.models import Evaluation, EvaluationStatus
from identities.application.invitations import send_invitation
from identities.domain.users import Role
from identities.models import Organization
from journals.models import LogEntry
from notifications.delivery import (
    confirm_accepted_notifications,
    deliver_email,
    deliver_pending_emails,
    retry_notifications,
    retry_uncertain_notifications,
)
from notifications.models import DeliveryState, EmailNotification
from teams.models import Team
from tests.identity_helpers import create_user
from tests.test_notification_logs import schedule_context

pytestmark = [pytest.mark.django_db, pytest.mark.functional, pytest.mark.integration]


@pytest.fixture(autouse=True)
def queue_only(settings):
    settings.EMAIL_DELIVER_ON_COMMIT = False
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"


def persist(send, schedule):
    assert send(schedule) == 1
    return EmailNotification.objects.latest("created_at")


def snapshot(queryset):
    return list(queryset.order_by("pk").values())


def test_worker_filters_protected_backlog_before_limit_and_keeps_other_mail():
    schedule = schedule_context(with_assignee=True)
    archived = persist(send_planning_confirmation, schedule)
    retry = persist(send_due_notification, schedule)
    schedule.team.is_active = False
    schedule.team.save(update_fields=["is_active"])
    EmailNotification.objects.filter(pk=retry.pk).update(
        state=DeliveryState.RETRY, attempts=2, error_code="smtp_451"
    )
    schedule.team = Team.objects.create(organization=schedule.team.organization, name="Active")
    schedule.save(update_fields=["team"])
    allowed = persist(send_due_notification, schedule)
    invitee = create_user("invited", Role.COACH)
    invitee.email = "invited@example.com"
    invitee.set_unusable_password()
    invitee.save()
    send_invitation(invitee)
    protected = EmailNotification.objects.filter(pk__in=[archived.pk, retry.pk])
    before = snapshot(protected)

    assert deliver_pending_emails(limit=1) == {"sent": 1}
    assert deliver_pending_emails(limit=1) == {"sent": 1}
    assert deliver_pending_emails(limit=1) == {}
    assert snapshot(protected) == before
    assert len(mail.outbox) == 2
    assert mail.outbox[0].extra_headers["Message-ID"] == f"<{allowed.pk}@assess-teams.local>"
    assert "/invitation/" in mail.outbox[1].body


@pytest.mark.parametrize("send", [send_planning_confirmation, send_due_notification])
@pytest.mark.parametrize("ambiguity", ["moved", "evaluation", "no_team", "no_org", "legacy"])
def test_pending_intention_requires_demonstrable_provenance(send, ambiguity):
    schedule = schedule_context(with_assignee=True)
    notification = persist(send, schedule)
    intent = EmailNotification.objects.filter(pk=notification.pk)
    if ambiguity == "moved":
        schedule.team = Team.objects.create(organization=schedule.team.organization, name="New")
        schedule.save(update_fields=["team"])
    elif ambiguity == "evaluation":
        schedule.evaluation = Evaluation.objects.create(
            organization=schedule.team.organization,
            index=2,
            name="Replacement",
            status=EvaluationStatus.VALIDATED,
        )
        schedule.save(update_fields=["evaluation"])
    elif ambiguity == "no_team":
        intent.update(team=None)
    elif ambiguity == "no_org":
        intent.update(organization=None)
    else:
        intent.update(schedule_notification=False, schedule=None)
    before = snapshot(intent)

    assert deliver_email(notification.pk) == "skipped"
    assert deliver_pending_emails() == {}
    assert snapshot(intent) == before
    assert not mail.outbox


def test_post_commit_does_not_submit_after_archive(settings, django_capture_on_commit_callbacks):
    settings.EMAIL_DELIVER_ON_COMMIT = True
    schedule = schedule_context(with_assignee=True)
    with django_capture_on_commit_callbacks(execute=True) as callbacks:
        notification = persist(send_due_notification, schedule)
        intent = EmailNotification.objects.filter(pk=notification.pk)
        before = snapshot(intent)
        Team.objects.filter(pk=schedule.team_id).update(is_active=False)
    assert len(callbacks) == 1
    assert snapshot(intent) == before
    assert not mail.outbox


@pytest.mark.parametrize("state", list(DeliveryState))
def test_archive_preserves_states_and_blocks_retry_and_reemission(state):
    schedule = schedule_context(with_assignee=True)
    notification = persist(send_due_notification, schedule)
    intent = EmailNotification.objects.filter(pk=notification.pk)
    intent.update(
        state=state, claimed_at=timezone.now(), attempts=2, error_code="existing_evidence"
    )
    Team.objects.filter(pk=schedule.team_id).update(is_active=False)
    before = snapshot(intent)

    assert retry_notifications(intent) == 0
    assert retry_uncertain_notifications(intent) == 0
    assert send_due_notification(schedule) == 1
    assert deliver_email(notification.pk) == "skipped"
    assert deliver_pending_emails() == {}
    assert snapshot(EmailNotification.objects.all()) == before
    assert not mail.outbox
    if state == DeliveryState.UNKNOWN:
        assert confirm_accepted_notifications(intent) == 1
        notification.refresh_from_db()
        assert notification.state == DeliveryState.SENT and notification.sent_at
        assert deliver_pending_emails() == {}
        assert not mail.outbox


def test_ambiguous_reemission_cannot_replace_cancelled_provenance():
    schedule = schedule_context(with_assignee=True)
    notification = persist(send_due_notification, schedule)
    intent = EmailNotification.objects.filter(pk=notification.pk)
    intent.update(state=DeliveryState.CANCELLED, team=None)
    before = snapshot(intent)

    assert send_due_notification(schedule) == 1
    assert snapshot(EmailNotification.objects.all()) == before
    assert deliver_pending_emails() == {}
    assert not mail.outbox


@pytest.mark.parametrize("state", [DeliveryState.FAILED, DeliveryState.UNKNOWN])
def test_admin_retries_only_currently_authorized_planning_recipients(state):
    schedule = schedule_context(with_assignee=True)
    valid = persist(send_planning_confirmation, schedule)
    stale = persist(send_due_notification, schedule)
    other = Organization.objects.create(name="Other")
    outsider = create_user("outsider", Role.COACH)
    outsider.email = "outsider@example.com"
    outsider.save()
    other.users.add(outsider)
    EmailNotification.objects.update(state=state, attempts=2, error_code="existing_evidence")
    intent = EmailNotification.objects.filter(pk=stale.pk)
    intent.update(user=outsider, recipient=outsider.email)
    before = snapshot(intent)

    retry = retry_notifications if state == DeliveryState.FAILED else retry_uncertain_notifications
    assert retry(EmailNotification.objects.all()) == 1
    assert deliver_pending_emails() == {"sent": 1}
    assert snapshot(intent) == before
    assert [message.to for message in mail.outbox] == [[valid.recipient]]
    intent.update(state=DeliveryState.PENDING)
    assert deliver_pending_emails() == {"cancelled": 1}
    assert LogEntry.objects.get(category="cancelled").actor_id is None
    assert len(mail.outbox) == 1


def test_worker_keeps_interrupted_intention_examinable_during_archive():
    schedule = schedule_context(with_assignee=True)
    notification = persist(send_due_notification, schedule)
    intent = EmailNotification.objects.filter(pk=notification.pk)
    intent.update(
        state=DeliveryState.SENDING, claimed_at=timezone.now() - timedelta(minutes=6), attempts=1
    )
    Team.objects.filter(pk=schedule.team_id).update(is_active=False)

    assert deliver_pending_emails() == {}
    notification.refresh_from_db()
    assert notification.state == DeliveryState.UNKNOWN
    assert notification.error_code == "worker_interrupted"
    assert retry_uncertain_notifications(intent) == 0
    assert deliver_pending_emails() == {}
    assert not mail.outbox
