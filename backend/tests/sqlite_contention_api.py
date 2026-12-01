"""Real API requests with signals after reads or business/Journal writes."""

from unittest.mock import patch

from tests.sqlite_contention_process import pause


def api_operation(pipe, kind, data, stack):
    from django.db import connection
    from django.urls import reverse
    from rest_framework.test import APIClient

    from identities.models import User
    from teams.adapters.api import views

    client = APIClient(enforce_csrf_checks=True)
    client.defaults["HTTP_ORIGIN"] = "https://testserver"
    client.force_login(User.objects.get(pk=data["admin"]))
    assert client.get(reverse("session-current"), secure=True).status_code == 200
    if kind == "api_hold":
        original = views.team_created

        def journal(*args):
            original(*args)
            pause(pipe, "written")

        stack.enter_context(patch.object(views, "team_created", journal))
    if kind == "api_upgrade":
        original = views.manageable_team

        def read(*args):
            team = original(*args)
            pause(pipe, "read")
            return team

        stack.enter_context(patch.object(views, "manageable_team", read))
    if kind == "api_archive_wait":
        original = views.manageable_team

        def wait_before_read(*args):
            assert connection.in_atomic_block
            pause(pipe, "archive_open")
            return original(*args)

        stack.enter_context(patch.object(views, "manageable_team", wait_before_read))
    if kind == "api_archive_hold":
        original = views.team_archived

        def hold_archive(*args):
            original(*args)
            assert connection.in_atomic_block
            pause(pipe, "written")

        stack.enter_context(patch.object(views, "team_archived", hold_archive))

    def invoke():
        if kind in {"api_upgrade", "api_archive_wait", "api_archive_hold"}:
            response = client.delete(
                reverse("team-detail", kwargs={"team_id": data["team"]}),
                secure=True,
                HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value,
            )
        else:
            response = client.post(
                reverse("team-list", kwargs={"organization_id": data["organization"]}),
                {"name": data["name"], "coach_ids": []},
                format="json",
                secure=True,
                HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value,
            )
        return [response.status_code, response.data, response["X-Correlation-ID"]]

    return invoke
