import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from identities.domain.users import Role
from identities.models import Organization
from journals.models import LogEntry, LogSource
from teams.models import Team
from tests.identity_helpers import create_superuser, create_user
from tests.taking_helpers import client_for, complete, taking_context
from tests.test_team_archive import archive
from tests.test_team_detail_integrity import business_state

pytestmark = [pytest.mark.django_db, pytest.mark.functional, pytest.mark.api]


def projection(team):
    return {
        "id": team.pk,
        "name": team.name,
        "organization_id": team.organization_id,
        "is_active": False,
    }


@pytest.mark.parametrize("role", ["superadmin", Role.ADMIN, Role.COACH])
def test_archives_project_only_allowed_teams_and_ignore_active_teams(role):
    own = Organization.objects.create(name="Own")
    other = Organization.objects.create(name="Other")
    actor = create_superuser() if role == "superadmin" else create_user("reader", role)
    second_coach = create_user("second-coach", Role.COACH)
    own.users.add(second_coach)
    if not actor.is_superuser:
        own.users.add(actor)
    assigned = Team.objects.create(name="A", organization=own, is_active=False)
    assigned.coaches.add(actor, second_coach)
    unassigned = Team.objects.create(name="B", organization=own, is_active=False)
    foreign = Team.objects.create(name="C", organization=other, is_active=False)
    foreign.coaches.add(actor)
    active = Team.objects.create(name="D", organization=own)
    active.coaches.add(actor)

    client = client_for(actor)
    url = reverse("team-archive-list")
    before = business_state()
    response = client.get(url, {"include_archived": "true", "organization_id": other.pk})

    allowed = [assigned]
    if role != Role.COACH:
        allowed.append(unassigned)
    if actor.is_superuser:
        allowed.append(foreign)
    assert response.status_code == 200
    assert response.json() == [projection(team) for team in allowed]
    assert business_state() == before
    log = LogEntry.objects.get(correlation_id=response["X-Correlation-ID"])
    assert log.source == LogSource.TEAMS and log.operation == "team-archive-list"
    assert log.team is None
    if not actor.is_superuser:
        hidden = client.get(reverse("team-detail", kwargs={"team_id": foreign.pk}))
        missing = client.get(reverse("team-detail", kwargs={"team_id": foreign.pk + 100}))
        assert hidden.status_code == missing.status_code == 404
        assert hidden.json() == missing.json()


@pytest.mark.parametrize("actor_kind", ["anonymous", "viewer", "inactive_coach"])
def test_archive_collection_refuses_session_or_role_without_disclosure(actor_kind):
    own = Organization.objects.create(name="Own")
    team = Team.objects.create(name="Private archive", organization=own, is_active=False)
    client = APIClient()
    if actor_kind != "anonymous":
        role = Role.VIEWER if actor_kind == "viewer" else Role.COACH
        actor = create_user("denied", role)
        own.users.add(actor)
        team.coaches.add(actor)
        client = client_for(actor)
        if actor_kind == "inactive_coach":
            actor.is_active = False
            actor.save(update_fields=["is_active"])

    response = client.get(reverse("team-archive-list"))
    assert response.status_code == 403
    assert set(response.json()) == {"detail"}
    assert "Private archive" not in str(response.json())


def test_team_005_archive_appears_on_next_read_until_coach_assignment_is_removed():
    own, coach, admin, run = taking_context()
    team = run.team
    team.coaches.add(coach)
    coach_client = client_for(coach)
    admin_client = client_for(admin)
    assert complete(coach_client, run).status_code == 200
    url = reverse("team-archive-list")
    detail = reverse("team-detail", kwargs={"team_id": team.pk})
    active = reverse("team-list", kwargs={"organization_id": own.pk})

    assert coach_client.get(url).json() == []
    assert archive(admin_client, team.pk).status_code == 204
    before = business_state()
    for client in (admin_client, coach_client):
        assert client.get(url).json() == [projection(team)]
        assert client.get(detail).json() == projection(team)
        assert client.get(active).json() == []
    assert business_state() == before
    assert [row["id"] for row in admin_client.get(active, {"include_archived": "true"}).json()] == [
        team.pk
    ]

    team.coaches.remove(coach)
    page = coach_client.get(url, {"page": 1})
    assert page.status_code == 200
    assert page.json() == {"count": 0, "next": None, "previous": None, "results": []}
    assert coach_client.get(detail).status_code == 404
    assert coach_client.get(url).json() == []
    assert admin_client.get(url).json() == [projection(team)]


def test_archive_collection_filters_before_pagination_and_validates_page():
    own = Organization.objects.create(name="Own")
    coach = create_user("coach", Role.COACH)
    own.users.add(coach)
    assigned = []
    for number in range(21):
        team = Team.objects.create(name=f"Assigned {number:02}", organization=own, is_active=False)
        team.coaches.add(coach)
        assigned.append(projection(team))
        Team.objects.create(name=f"Hidden {number:02}", organization=own, is_active=False)
    client = client_for(coach)
    url = reverse("team-archive-list")
    first = client.get(url, {"page": 1})
    second = client.get(url, {"page": 2})
    assert first.status_code == second.status_code == 200
    assert first.json()["count"] == second.json()["count"] == 21
    assert first.json()["results"] + second.json()["results"] == assigned
    invalid = client.get(url, {"page": 0})
    assert invalid.status_code == 400
    assert set(invalid.json()) == {"page"}
    assert client.get(url, {"page": 3}).status_code == 404
