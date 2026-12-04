from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from assessments.application.expected_evaluations import ensure_expected_evaluation
from assessments.models import (
    Evaluation,
    EvaluationRun,
    EvaluationRunState,
    EvaluationSchedule,
    EvaluationStatus,
    ScheduleMode,
)
from identities.domain.users import Role
from journals.models import ActivityAction, ActivityEntry
from notifications.models import EmailNotification
from teams.models import Team
from tests.identity_helpers import create_superuser, create_user
from tests.managed_user_helpers import csrf_post
from tests.test_evaluation_schedules import logged_in_client, payload, planning_context

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def suggestions_url(organization):
    return reverse("evaluation-schedule-suggestions", args=[organization.pk])


def history(team, evaluation, intended, completed_by, completed_at):
    schedule = EvaluationSchedule.objects.create(
        team=team,
        evaluation=evaluation,
        assignee=intended,
        mode=ScheduleMode.IMMEDIATE,
        first_due_date=timezone.localdate(),
    )
    run = ensure_expected_evaluation(schedule)
    run.state = EvaluationRunState.COMPLETED
    run.completed_at = completed_at
    run.completed_by = completed_by
    run.completed_by_name = completed_by.username
    run.save()
    return schedule


@pytest.mark.functional
def test_latest_planned_responsible_is_read_from_completed_history_across_models():
    organization, team, old_model = planning_context()
    intended = team.coaches.get()
    admin = create_user("admin", Role.ADMIN)
    admin.email = "admin@example.com"
    admin.save(update_fields=["email"])
    organization.users.add(admin)
    newer_model = Evaluation.objects.create(
        organization=organization, index=2, name="Other", status=EvaluationStatus.VALIDATED
    )
    first_time = timezone.now() - timedelta(days=1)
    history(team, old_model, admin, admin, first_time)
    latest = history(team, newer_model, intended, admin, timezone.now())
    latest.assignee = admin
    latest.save(update_fields=["assignee"])
    empty = Team.objects.create(organization=organization, name="New")
    Team.objects.create(organization=organization, name="Archived", is_active=False)
    client = logged_in_client(admin)

    response = client.get(suggestions_url(organization))

    assert response.status_code == 200
    assert response.json() == {
        "assignees": [
            {"id": intended.pk, "identifier": intended.username, "user_type": "Coach"},
            {"id": admin.pk, "identifier": admin.username, "user_type": "Admin"},
        ],
        "suggestions": [
            {"team_id": empty.pk, "assignee_id": None},
            {"team_id": team.pk, "assignee_id": intended.pk},
        ],
    }


@pytest.mark.parametrize("change", ["inactive", "no_email", "left", "role_changed", "deleted"])
def test_latest_inadmissible_responsible_is_neither_exposed_nor_replaced_by_an_older_one(change):
    organization, team, model = planning_context()
    intended = team.coaches.get()
    root = create_superuser()
    root.email = "root@example.com"
    root.save(update_fields=["email"])
    history(team, model, root, root, timezone.now() - timedelta(days=1))
    history(team, model, intended, root, timezone.now())
    if change == "inactive":
        intended.is_active = False
    elif change == "no_email":
        intended.email = ""
    elif change == "left":
        organization.users.remove(intended)
    elif change == "role_changed":
        intended.role = Role.VIEWER.value
    if change == "deleted":
        intended.delete()
    else:
        intended.save()
    response = logged_in_client(root).get(suggestions_url(organization))
    assert response.status_code == 200
    assert [candidate["id"] for candidate in response.json()["assignees"]] == [root.pk]
    assert response.json()["suggestions"] == [{"team_id": team.pk, "assignee_id": None}]


def test_suggestions_scope_is_checked_for_anonymous_admin_coach_and_global_admin():
    north, _, _ = planning_context()
    south, south_team, model = planning_context("South")
    admin = create_user("admin", Role.ADMIN)
    north.users.add(admin)
    coach = north.users.get(role=Role.COACH.value)
    root = create_superuser()
    root.email = "root@example.com"
    root.save(update_fields=["email"])
    other_root = create_superuser("other-root")
    history(south_team, model, other_root, root, timezone.now())

    assert APIClient().get(suggestions_url(south)).status_code == 403
    assert logged_in_client(coach).get(suggestions_url(north)).status_code == 403
    assert logged_in_client(admin).get(suggestions_url(south)).status_code == 404
    response = logged_in_client(root).get(suggestions_url(south))
    assert response.status_code == 200
    assert root.pk in {candidate["id"] for candidate in response.json()["assignees"]}
    assert other_root.pk not in {candidate["id"] for candidate in response.json()["assignees"]}
    assert response.json()["suggestions"] == [{"team_id": south_team.pk, "assignee_id": None}]


@pytest.mark.functional
def test_confirmed_individual_creations_keep_their_own_effects_around_a_real_refusal():
    organization, team, model = planning_context()
    second_team = Team.objects.create(organization=organization, name="Second")
    coach = team.coaches.get()
    second_team.coaches.add(coach)
    client = logged_in_client(create_superuser())
    route = reverse("evaluation-schedule-list")
    first = payload(organization, team, model, ScheduleMode.MONTHLY)
    second = payload(organization, second_team, model, ScheduleMode.MONTHLY)

    assert [csrf_post(client, route, data).status_code for data in (first, first, second)] == [
        201,
        400,
        201,
    ]
    assert set(EvaluationSchedule.objects.values_list("team_id", "assignee_id")) == {
        (team.pk, coach.pk),
        (second_team.pk, coach.pk),
    }
    assert (
        EvaluationRun.objects.filter(assignee=coach, due_date=first["first_due_date"]).count() == 2
    )
    assert ActivityEntry.objects.filter(action=ActivityAction.EVALUATION_SCHEDULED).count() == 2
    assert EmailNotification.objects.filter(user=coach, subject="Évaluation planifiée").count() == 2


@pytest.mark.contract
def test_openapi_documents_planning_suggestions():
    schema = APIClient().get(reverse("schema"), HTTP_ACCEPT="application/json").json()
    operation = schema["paths"]["/api/admin/planning/suggestions/{organization_id}/"]["get"]
    assert {"cookieAuth": []} in operation["security"]
    assert set(operation["responses"]) == {"200", "403", "404", "500"}
    assert operation["parameters"][0]["schema"]["type"] == "integer"
    components = schema["components"]["schemas"]
    assert set(components["ScheduleSuggestions"]["required"]) == {"assignees", "suggestions"}
    assert components["ScheduleSuggestion"]["properties"]["assignee_id"]["nullable"] is True
