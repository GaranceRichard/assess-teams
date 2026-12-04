import pytest
from django.urls import reverse

from assessments.models import EvaluationRunState, EvaluationStatus
from identities.domain.users import Role
from journals.models import ActivityAction, ActivityEntry
from tests.identity_helpers import create_superuser, create_user
from tests.managed_user_helpers import csrf_post, csrf_put
from tests.taking_helpers import (
    client_for,
    complete,
    revision_answers,
    route,
    save,
    start,
    taking_context,
)

pytestmark = [pytest.mark.django_db, pytest.mark.functional, pytest.mark.api]


@pytest.mark.parametrize("status", [EvaluationStatus.DRAFT, EvaluationStatus.ARCHIVED])
def test_new_taking_requires_a_validated_model_even_for_an_admin(status):
    _, coach, admin, run = taking_context()
    run.evaluation.status = status
    run.evaluation.save(update_fields=["status"])
    for actor in (coach, admin):
        assert start(client_for(actor), run).status_code == 400
    run.refresh_from_db()
    assert run.state == EvaluationRunState.NOT_STARTED
    assert not run.questions.exists()
    assert not ActivityEntry.objects.exists()


def archive(admin, run):
    url = reverse("evaluation-archive", kwargs={"evaluation_id": run.evaluation_id})
    assert csrf_post(client_for(admin), url, {}).status_code == 200


def assert_archived_refusal(response):
    assert response.status_code == 400
    assert response.json()["code"] == "evaluation_archived"
    assert "archivé" in response.json()["detail"]


def test_archiving_protects_open_draft_for_coach_admin_and_superadmin():
    org, coach, admin, run = taking_context()
    client = client_for(coach)
    question_id = start(client, run).json()["questions"][0]["question_id"]
    assert save(client, run, question_id, 0).status_code == 204
    before = client.get(route(run)).json()["questions"]
    archive(admin, run)

    for actor in (coach, admin, create_superuser()):
        actor_client = client_for(actor)
        assert_archived_refusal(save(actor_client, run, question_id, 10))
        assert_archived_refusal(csrf_post(actor_client, route(run, "finalize"), {}))
        resumed = start(actor_client, run).json()
        assert resumed["evaluation_archived"] is True
        assert resumed["questions"] == before
        row = actor_client.get(reverse("evaluation-run-list")).json()[0]
        assert row["evaluation_archived"] is True
        assert row["can_revise"] is False

    viewer = create_user("view-only", Role.VIEWER)
    org.users.add(viewer)
    assert save(client_for(viewer), run, question_id, 10).status_code == 403
    assert run.questions.values_list("score", flat=True).get(index=1) == 0
    assert not ActivityEntry.objects.filter(action=ActivityAction.EVALUATION_COMPLETED).exists()


def test_archiving_preserves_completed_notes_and_revision_provenance():
    _, coach, admin, run = taking_context()
    client = client_for(coach)
    admin_client = client_for(admin)
    assert complete(client, run).status_code == 200
    revised = csrf_put(admin_client, route(run, "revision"), revision_answers(run, 4))
    assert revised.status_code == 200
    snapshot = {**revised.json(), "can_revise": False, "evaluation_archived": True}

    archive(admin, run)

    for actor_client in (admin_client, client_for(create_superuser())):
        refused = csrf_put(actor_client, route(run, "revision"), revision_answers(run, 10))
        assert_archived_refusal(refused)
        assert actor_client.get(route(run)).json() == snapshot
    assert csrf_put(client, route(run, "revision"), revision_answers(run)).status_code == 403
    completed = csrf_post(admin_client, route(run, "finalize"), {})
    assert completed.status_code == 200
    assert completed.json() == snapshot
    assert list(run.questions.values_list("score", flat=True)) == [4, 4]
    assert ActivityEntry.objects.filter(action=ActivityAction.EVALUATION_COMPLETED).count() == 1
    assert ActivityEntry.objects.filter(action=ActivityAction.EVALUATION_REVISED).count() == 1


def test_start_refuses_a_team_from_another_organization_even_with_a_local_model():
    _, _, admin, run = taking_context()
    _, _, _, foreign = taking_context("South")
    run.team = foreign.team
    run.save(update_fields=["team"])
    assert start(client_for(admin), run).status_code == 400
    run.refresh_from_db()
    assert run.state == EvaluationRunState.NOT_STARTED
    assert not run.questions.exists()
