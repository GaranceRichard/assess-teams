import pytest
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.mark.api
@pytest.mark.contract
def test_schema_documents_taking_endpoints_and_notes_contract():
    schema = APIClient().get(reverse("schema"), HTTP_ACCEPT="application/json").json()
    paths = schema["paths"]
    collection = paths["/api/evaluations/"]["get"]
    assert "created_at ASC" in collection["description"]
    assert "completed_at DESC" in collection["description"]
    detail = paths["/api/evaluations/{run_id}/"]
    score = paths["/api/evaluations/{run_id}/responses/{question_id}/"]["put"]
    finalize = paths["/api/evaluations/{run_id}/finalize/"]["post"]
    revision = paths["/api/evaluations/{run_id}/revision/"]["put"]
    assert {"cookieAuth": []} in collection["security"]
    assert set(collection["responses"]) == {"200", "400", "403", "404", "500"}
    assert set(detail["get"]["responses"]) == {"200", "403", "404", "500"}
    for operation in [detail["post"], finalize, revision]:
        assert {"cookieAuth": []} in operation["security"]
        assert set(operation["responses"]) == {"200", "400", "403", "404", "500"}
    assert set(score["responses"]) == {"204", "400", "403", "404", "500"}
    for operation in [detail["post"], score, finalize, revision]:
        assert "périmètre est revérifié sur la passation verrouillée" in operation["description"]
    for operation in (score, finalize, revision):
        assert "evaluation_archived" in operation["description"]
    reference = score["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    component = schema["components"]["schemas"][reference.split("/")[-1]]
    assert component["required"] == ["score"]
    assert component["properties"]["score"] == {
        "type": "integer",
        "minimum": 0,
        "maximum": 10,
    }
    collection_schema = collection["responses"]["200"]["content"]["application/json"]["schema"]
    row_schema = schema["components"]["schemas"][collection_schema["$ref"].split("/")[-1]]["oneOf"][
        0
    ]["items"]
    row = schema["components"]["schemas"][row_schema["$ref"].split("/")[-1]]
    assert row["properties"]["evaluation_archived"]["type"] == "boolean"
    assert {"assigned_to", "filled_by", "completed_at", "revised_by", "revised_at"} <= set(
        row["properties"]
    )
