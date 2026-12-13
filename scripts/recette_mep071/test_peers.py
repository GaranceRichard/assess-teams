"""Isolated production Django, SQLite file and actual process barrier checks."""

import json
import os
import secrets
import subprocess
import sys
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from inputs import digest, load_permit, read_json
from inspect_db import report
from metrics import Evidence
from scenarios import execute
from test_instruments import dump

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
DEPENDENCIES = Path(sys.executable).parent.parent / "Lib" / "site-packages"


def seed(root):
    sys.path.insert(0, str(BACKEND))
    from tests.installation_helpers import (
        change_document,
        installation_file,
        provision_database,
    )

    configuration = installation_file(root)
    database = root / "data" / "assess.sqlite3"
    database.parent.mkdir()
    provision_database(configuration, database)
    change_document(configuration, "http.origin", "https://assess.example:8443")
    os.environ["ASSESS_CONFIG_FILE"] = str(configuration)
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings_production"

    import django
    from django.core.management import call_command

    django.setup()
    call_command("migrate", verbosity=0, interactive=False)
    from assessments.application.expected_evaluations import ensure_expected_evaluation
    from assessments.application.taking import complete_evaluation, start_evaluation
    from assessments.models import EvaluationRun, EvaluationSchedule, ScheduleMode
    from django.db import connections
    from identities.models import Organization, User
    from teams.models import Team
    from tests.taking_helpers import taking_context

    organization, coach, admin, run = taking_context("Fictitious-bank")
    beta = Organization.objects.create(name="Beta bank")
    run.team.coaches.add(coach)
    start_evaluation(run, coach)
    run.questions.filter(index=1).update(score=5)
    items = [(coach, run)]
    for number in (2, 3, 4):
        other = User.objects.create(username=f"synthetic-coach-{number}", role="Coach")
        organization.users.add(other)
        team = Team.objects.create(
            name=f"Fictitious team {number}", organization=organization
        )
        team.coaches.add(other)
        schedule = EvaluationSchedule.objects.create(
            team=team,
            evaluation=run.evaluation,
            assignee=other,
            mode=ScheduleMode.IMMEDIATE,
            first_due_date=run.due_date,
        )
        other_run = ensure_expected_evaluation(schedule)
        start_evaluation(other_run, other)
        other_run.questions.filter(index=1).update(score=5)
        items.append((other, other_run))
    for member, active in items:
        previous = EvaluationRun.objects.create(
            schedule=active.schedule,
            team=active.team,
            team_name=active.team.name,
            organization=organization,
            organization_name=organization.name,
            evaluation=run.evaluation,
            evaluation_name=run.evaluation.name,
            assignee=member,
            assignee_name=member.username,
            due_date=active.due_date - timedelta(days=1),
        )
        start_evaluation(previous, member)
        previous.questions.update(score=5)
        complete_evaluation(previous, member)
    for user in [admin, *(member for member, _ in items)]:
        private_password = secrets.token_urlsafe(24)
        user.set_password(private_password)
        user.save(update_fields=["password"])
        dump(
            root / f"{user.pk}.json",
            {"username": user.username, "password": private_password},
        )
    marker = {
        "version": 1,
        "purpose": "fictional-clone",
        "campaign": "isolated-bank",
        "authorization": "instrument-test",
        "isolated": True,
        "fictional": True,
        "candidate": "d" * 40,
        "database": "data/assess.sqlite3",
        "configuration": "instance.json",
        "origin": "https://assess.example:8443",
        "address": "127.0.0.1",
        "organizations": [organization.pk, beta.pk],
        "minimum_free_bytes": 1024**2,
    }
    dump(root / "permit.json", marker)
    dump(
        root / "plan.json",
        {
            "actors": [{"id": admin.pk, "credentials": f"{admin.pk}.json"}],
            "first": {
                "organization": organization.pk,
                "run": run.pk,
                "evaluation": run.evaluation_id,
                "team": run.team_id,
            },
            "workers_suspended": True,
            "background_writers_suspended": True,
        },
    )
    dump(
        root / "charge.json",
        {
            "ca": "bank.crt",
            "pids": [],
            "tasks": ["a", "b", "c", "d", "e"],
            "clients": [
                {
                    "alias": f"c{index}",
                    "actor": member.pk,
                    "run": active.pk,
                    "question": active.questions.get(index=1).source_question_id,
                    "family": active.evaluation.family_id,
                    "results_version": active.evaluation_id,
                    "credentials": f"{member.pk}.json",
                }
                for index, (member, active) in enumerate(items, 1)
            ],
        },
    )
    connections.close_all()
    # The fixture helper owns this temporary secret and removes it at interpreter exit.
    # Move a private copy into the guarded clone for its own child interpreters.
    original = (
        configuration.parent / read_json(configuration)["secrets"]["django_key_file"]
    )
    (root / "private.key").write_bytes(original.read_bytes())
    change_document(configuration, "secrets.django_key_file", "private.key")


@pytest.fixture
def bank(tmp_path):
    subprocess.run(
        [sys.executable, "-B", str(Path(__file__)), str(tmp_path)], check=True
    )
    marker = tmp_path / "permit.json"
    return load_permit(marker, digest(marker))


@pytest.mark.parametrize(
    "case, expected",
    [
        ("api_nominal", 201),
        ("write_short", 201),
        ("write_busy", 500),
        ("commit_rollback", 500),
        ("stop_transaction", "process_stopped_before_commit"),
    ],
)
def test_real_django_and_sqlite_boundaries(bank, case, expected):
    args = SimpleNamespace(case=case, backend=BACKEND, dependencies=DEPENDENCIES)
    with Evidence(bank, case) as evidence:
        execute(args, bank, "d" * 40, evidence, read_json(bank.root / "plan.json"))
    outcome = read_json(evidence.path / "results.json")
    assert outcome["status"] == expected
    with (evidence.path / "events.jsonl").open(encoding="utf-8") as stream:
        events = [json.loads(line) for line in stream]
    assert any(item["event"] == "joined" for item in events)
    if case == "commit_rollback":
        assert any(item["event"] == "before_commit" for item in events)
        assert any(item["event"] == "rolled_back" for item in events)
    assert report(bank, BACKEND, full=True)["ok"]


if __name__ == "__main__":
    seed(Path(sys.argv[1]))
