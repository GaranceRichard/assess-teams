import pytest
from django.urls import reverse
from jsonschema import Draft4Validator
from rest_framework.test import APIClient

pytestmark = [pytest.mark.api, pytest.mark.contract]


def test_schema_describes_the_archives_collection_and_its_responses():
    client = APIClient()
    response = client.get(reverse("schema"), HTTP_ACCEPT="application/json")
    assert response.status_code == 200
    assert client.get(reverse("swagger-ui")).status_code == 200
    schema = response.json()
    route = schema["paths"]["/api/admin/teams/archived/"]
    assert set(route) == {"get"}
    operation = route["get"]
    assert operation["security"] == [{"cookieAuth": []}]
    assert "requestBody" not in operation
    assert "C04" in operation["description"]
    assert operation["parameters"] == [
        {"in": "query", "name": "page", "schema": {"type": "integer", "minimum": 1}}
    ]
    responses = operation["responses"]
    assert set(responses) == {"200", "400", "403", "404", "500"}
    page = schema["components"]["schemas"]["TeamDetailPage"]["properties"]
    assert page["next"]["nullable"] and page["previous"]["nullable"]
    examples = {
        "200": {
            "count": 41,
            "next": "http://testserver/api/admin/teams/archived/?page=3",
            "previous": "http://testserver/api/admin/teams/archived/?page=1",
            "results": [{"id": 1, "name": "Alpha", "organization_id": 7, "is_active": False}],
        },
        "400": {"page": ["Invalid page number."]},
        "403": {"detail": "Refused."},
        "404": {"detail": "Invalid page."},
    }
    for status, example in examples.items():
        contract = responses[status]["content"]["application/json"]["schema"]
        validator = Draft4Validator({**contract, "components": schema["components"]})
        validator.validate(example)
        if status == "200":
            validator.validate(example["results"])
            validator.validate([])
