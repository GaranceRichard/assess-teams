import uuid

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from notifications.eligibility import planning_intentions, requeue_planning
from notifications.models import DeliveryState, EmailNotification


def _resume_cancelled(notification, defaults):
    cancelled = EmailNotification.objects.filter(pk=notification.pk, state=DeliveryState.CANCELLED)
    changes = {"state": DeliveryState.PENDING, "attempts": 0, "next_attempt_at": timezone.now()}
    if defaults.get("schedule_notification"):
        # A matching key alone is insufficient to prove historical identity.
        scope = ("schedule", "user", "organization", "team", "evaluation", "recipient")
        provenance = {field: defaults.get(field) for field in scope}
        return requeue_planning(cancelled.filter(**provenance), **changes)
    return cancelled.exclude(planning_intentions()).update(**defaults, **changes)


def enqueue_email(*, recipient, subject, body, event_key=None, **context):
    defaults = {"recipient": recipient, "subject": subject, "body": body, **context}
    notification, created = EmailNotification.objects.get_or_create(
        event_key=event_key or str(uuid.uuid4()),
        defaults=defaults,
    )
    if not created:
        created = bool(_resume_cancelled(notification, defaults))
    if created and settings.EMAIL_DELIVER_ON_COMMIT:
        from notifications.delivery import deliver_email

        transaction.on_commit(lambda: deliver_email(notification.pk), robust=True)
    return notification
