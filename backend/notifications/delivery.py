import uuid
from datetime import timedelta
from functools import partial

from django.conf import settings
from django.db.models import F
from django.utils import timezone

from journals.models import LogLevel, LogSource
from journals.services import record_log
from notifications.eligibility import (
    delivery_candidates,
    planning_intentions,
    planning_refusal,
    requeue_planning,
)
from notifications.models import DeliveryState, EmailNotification
from notifications.transport import send_email


def notification_body(notification):
    if not notification.invitation:
        return notification.body
    from identities.application.invitations import invitation_url

    user = notification.user
    if (
        not user
        or not user.is_active
        or user.has_usable_password()
        or user.email.casefold() != notification.recipient.casefold()
        or notification.created_at
        < timezone.now() - timedelta(seconds=settings.PASSWORD_RESET_TIMEOUT)
    ):
        return None
    return notification.body.replace("{invitation_url}", invitation_url(user))


def record_delivery(notification, state):
    actor = notification.user
    if notification.schedule_notification and state == DeliveryState.CANCELLED:
        actor = None
    record_log(
        level=LogLevel.INFO if state == DeliveryState.SENT else LogLevel.WARNING,
        source=LogSource.NOTIFICATIONS,
        actor=actor,
        organization=notification.organization,
        team=notification.team,
        evaluation=notification.evaluation,
        operation="Envoi d’une notification par courriel",
        category=state,
        message=(
            "Notification d’évaluation envoyée."
            if state == DeliveryState.SENT and notification.evaluation_id
            else f"Notification par courriel : {state}. Référence : {notification.pk}."
        ),
    )


def _submit(notification, claimed):
    guard = None
    if notification.schedule_notification:
        guard = partial(planning_refusal, claimed)
        if refusal := guard():
            return refusal, ""
    body = notification_body(notification)
    if body is None:
        return DeliveryState.CANCELLED, ""
    return send_email(
        notification.subject, body, notification.recipient, notification.pk, before_submit=guard
    )


def deliver_email(notification_id):
    now = timezone.now()
    claim = uuid.uuid4()
    ready = delivery_candidates(
        EmailNotification.objects.filter(
            pk=notification_id,
            state__in=[DeliveryState.PENDING, DeliveryState.RETRY],
            next_attempt_at__lte=now,
        )
    )
    prior = ready.values("state", "claim", "claimed_at", "attempts", "next_attempt_at").first()
    if prior is None or not ready.filter(**prior).update(
        state=DeliveryState.SENDING, claim=claim, claimed_at=now, attempts=F("attempts") + 1
    ):
        return "skipped"
    notification = EmailNotification.objects.select_related(
        "user", "organization", "team", "evaluation"
    ).get(pk=notification_id)
    claimed = EmailNotification.objects.filter(
        pk=notification_id, claim=claim, state=DeliveryState.SENDING
    )
    # The claim is committed before any network I/O in the worker or on_commit callback.
    state, error = _submit(notification, claimed)
    if state == "skipped":
        claimed.update(**prior)
        return state
    if state == DeliveryState.RETRY and notification.attempts >= settings.EMAIL_MAX_ATTEMPTS:
        state = DeliveryState.FAILED
    delay = min(60 * 2 ** min(notification.attempts - 1, 10), 3600)
    # If the archive committed after a recipient refusal, keep the protected intention intact.
    final = delivery_candidates(claimed) if state == DeliveryState.CANCELLED else claimed
    updated = final.update(
        state=state,
        error_code=error,
        claim=None,
        next_attempt_at=now + timedelta(seconds=delay),
        sent_at=timezone.now() if state == DeliveryState.SENT else None,
    )
    if not updated and state == DeliveryState.CANCELLED:
        claimed.update(**prior)
        return "skipped"
    record_delivery(notification, state)
    return state


def deliver_pending_emails(limit=100):
    now = timezone.now()
    interrupted = EmailNotification.objects.filter(
        state=DeliveryState.SENDING, claimed_at__lt=now - timedelta(minutes=5)
    )
    # An idle poll must not acquire SQLite's writer lock.
    if interrupted.exists():
        interrupted.update(state=DeliveryState.UNKNOWN, error_code="worker_interrupted", claim=None)
    pending = delivery_candidates(
        EmailNotification.objects.filter(
            state__in=[DeliveryState.PENDING, DeliveryState.RETRY], next_attempt_at__lte=now
        )
    ).order_by("next_attempt_at", "pk")
    counts = {}
    for notification_id in list(pending.values_list("pk", flat=True)[:limit]):
        state = str(deliver_email(notification_id))
        counts[state] = counts.get(state, 0) + 1
    return counts


def _retry(queryset):
    changes = {
        "state": DeliveryState.PENDING,
        "next_attempt_at": timezone.now(),
        "attempts": 0,
        "error_code": "",
    }
    if queryset.model is not EmailNotification:
        return queryset.update(**changes)
    return queryset.exclude(planning_intentions()).update(**changes) + requeue_planning(
        queryset, **changes
    )


def retry_notifications(queryset):
    # A sent or in-flight notification can never be intentionally resent by this action.
    return _retry(queryset.filter(state__in=[DeliveryState.FAILED, DeliveryState.RETRY]))


def retry_uncertain_notifications(queryset):
    # Explicit operator action only, after checking the SMTP acceptance logs.
    return _retry(queryset.filter(state=DeliveryState.UNKNOWN))


def confirm_accepted_notifications(queryset):
    return queryset.filter(state=DeliveryState.UNKNOWN).update(
        state=DeliveryState.SENT, sent_at=timezone.now(), error_code="", claim=None
    )
