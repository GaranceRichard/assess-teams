import pytest

from assessments.models import Evaluation, EvaluationStatus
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
from tests.test_appreciation_markers import MARKERS, detail
from tests.test_evaluation_lifecycle import transition
from tests.test_evaluation_versions import new_version

pytestmark = [pytest.mark.django_db, pytest.mark.functional, pytest.mark.api]


@pytest.mark.parametrize("completed", [False, True])
def test_run_snapshot_retains_exact_markers_through_revision_and_archival(completed):
    _, coach, admin, run = taking_context()
    source = run.evaluation
    source.status = EvaluationStatus.DRAFT
    source.save(update_fields=["status"])
    question = source.questions.first()
    admin_client = client_for(admin)
    assert (
        csrf_put(
            admin_client,
            detail(question),
            {
                "name": question.name,
                "appreciation_markers": MARKERS,
            },
        ).status_code
        == 200
    )
    assert transition(admin_client, source, "validate").status_code == 200
    coach_client = client_for(coach)
    started = start(coach_client, run)
    assert started.status_code == 200
    assert started.json()["questions"][0]["appreciation_markers"] == MARKERS
    assert started.json()["questions"][1]["appreciation_markers"] == []
    if completed:
        assert complete(coach_client, run).status_code == 200
    else:
        question_id = started.json()["questions"][0]["question_id"]
        assert save(coach_client, run, question_id, 3).status_code == 204
    copied = Evaluation.objects.get(pk=new_version(admin_client, source).json()["id"])
    assert (
        csrf_put(
            admin_client,
            detail(copied.questions.first()),
            {
                "name": question.name,
                "appreciation_markers": [{"score": 8, "text": "Nouveau texte"}],
            },
        ).status_code
        == 200
    )
    # A change to the source must not appear in the existing run snapshot.
    source.questions.filter(pk=question.pk).update(appreciation_markers=[])
    before = coach_client.get(route(run)).json()
    assert before["questions"][0]["appreciation_markers"] == MARKERS
    if completed:
        revision = csrf_put(admin_client, route(run, "revision"), revision_answers(run, 8))
        assert revision.status_code == 200
        revised = revision.json()
        assert revised["questions"][0]["appreciation_markers"] == MARKERS
        assert revised["completed_at"] == before["completed_at"]
        assert revised["filled_by"] == before["filled_by"]
        assert all(q["score"] == 8 for q in revised["questions"])
        before = coach_client.get(route(run)).json()

    assert transition(admin_client, copied, "validate").status_code == 200
    expected = {**before, "evaluation_archived": True}
    if completed:
        refused = csrf_put(admin_client, route(run, "revision"), revision_answers(run, 10))
        replay = csrf_post(coach_client, route(run, "finalize"), {})
        assert replay.status_code == 200
        assert replay.json() == expected
    else:
        refused = save(coach_client, run, question_id, 10)
    assert refused.status_code == 400
    assert refused.json()["code"] == "evaluation_archived"
    assert coach_client.get(route(run)).json() == expected
