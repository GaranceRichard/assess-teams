from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

from django.core import mail

from assessments.application.schedule_notifications import (
    deliver_due_schedules,
    send_due_notification,
    send_planning_confirmation,
)
from notifications.delivery import (
    deliver_pending_emails,
    retry_notifications,
    retry_uncertain_notifications,
)
from notifications.models import DeliveryState, EmailNotification
from tests.c05_joint_fixtures import due_context, intention, on_worker, snapshot
from tests.taking_helpers import client_for, complete, route, save, start
from tests.test_team_archive import archive


def mixed_workers():
    archived, coach, admin, run = due_context("Archived")
    coach_client = client_for(coach)
    initial = start(coach_client, run)
    assert initial.status_code == 200
    question = initial.json()["questions"][0]["question_id"]
    assert save(coach_client, run, question, 7).status_code == 204

    intention(send_planning_confirmation, archived)
    cancelled = intention(send_due_notification, archived)
    cancelled.state = DeliveryState.CANCELLED
    cancelled.save(update_fields=["state"])

    initial_due = archived.next_due_date
    for index, state in enumerate(
        (DeliveryState.RETRY, DeliveryState.FAILED, DeliveryState.UNKNOWN)
    ):
        archived.next_due_date = initial_due - timedelta(days=index + 1)
        old = intention(send_due_notification, archived)
        old.state = state
        old.error_code = "existing_evidence"
        old.attempts = index + 1
        old.save(update_fields=["state", "error_code", "attempts"])
    archived.refresh_from_db()  # Temporary dates differentiated the persisted historical keys.

    active, *_ = due_context("Active")
    today = active.next_due_date
    before = snapshot(archived.team_id)
    assert archive(client_for(admin), archived.team_id).status_code == 204
    assert snapshot(archived.team_id) == before
    query = EmailNotification.objects.filter(team_id=archived.team_id)
    assert retry_notifications(query) == retry_uncertain_notifications(query) == 0
    assert send_due_notification(archived) == 1  # The cancelled historical key stays closed.

    assert deliver_due_schedules(today) == 1
    assert deliver_pending_emails() == {"sent": 1}
    assert deliver_due_schedules(today) == 0
    assert deliver_pending_emails() == {}
    assert active.runs.count() == 1

    concurrent, *_ = due_context("Concurrent")
    intention(send_planning_confirmation, concurrent)
    together = Barrier(2)

    def with_barrier(operation):
        together.wait(timeout=15)
        return operation()

    def generate():
        return with_barrier(lambda: deliver_due_schedules(today))

    def emit():
        return with_barrier(deliver_pending_emails)

    with ThreadPoolExecutor(max_workers=2) as pool:
        generation = pool.submit(on_worker, generate)
        submission = pool.submit(on_worker, emit)
        assert generation.result(timeout=25) == 1
        assert submission.result(timeout=25).get("sent", 0) >= 1

    assert deliver_due_schedules(today) == 0
    deliver_pending_emails()
    assert deliver_pending_emails() == {}
    assert concurrent.runs.count() == 1
    assert snapshot(archived.team_id) == before
    allowed = EmailNotification.objects.exclude(team_id=archived.team_id)
    assert allowed.count() == 3 and allowed.filter(state=DeliveryState.SENT).count() == 3
    assert sorted(message.extra_headers["Message-ID"] for message in mail.outbox) == sorted(
        f"<{pk}@assess-teams.local>" for pk in allowed.values_list("pk", flat=True)
    )

    assert coach_client.get(route(run)).status_code == 200
    resumed = start(coach_client, run)
    assert resumed.status_code == 200
    assert (
        next(row for row in resumed.json()["questions"] if row["question_id"] == question)["score"]
        == 7
    )
    assert complete(coach_client, run).status_code == 200
    assert list(query.order_by("pk").values()) == before["notifications.EmailNotification"]
