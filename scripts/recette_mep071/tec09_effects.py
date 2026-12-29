"""Compare tentative writes with the immutable starting projection."""

import hashlib
import json
from datetime import UTC, datetime

from checks import question_shape
from inputs import positive_id, require
from snapshot import expurgate


def row(state, table, key):
    matches = [item for item in state[table] if item["id"] == key]
    require(len(matches) == 1, "TARGET_MISSING")
    return matches[0]


def precondition(case, plan, old):
    data = plan["first"]
    require(not plan.get("second"), "SINGLE_TARGET_REQUIRED")
    actors = plan["actors"]
    require(len(actors) == (2 if case == "double_finalize" else 1), "ACTOR_COUNT")
    run = row(old, "runs", positive_id(data["run"]))
    require(
        data.get("organization", run["organization_id"]) == run["organization_id"],
        "RUN_SCOPE",
    )
    notes = [item for item in old["notes"] if item["run_id"] == run["id"]]
    require(
        run["state"] == "in_progress"
        and not run["completed_at"]
        and not run["completed_by_id"]
        and notes,
        "STARTED_RUN_REQUIRED",
    )
    if case == "double_finalize":
        require(all(item["score"] is not None for item in notes), "MISSING_SCORE")
    else:
        source = positive_id(data["evaluation"])
        require(
            source == run["evaluation_id"]
            and question_shape(old, source)
            and any(item["score"] is not None for item in notes),
            "COPY_FIXTURE",
        )


def activity(old, pending, actor, organization, action, team=None):
    entries = pending["journal"]
    require(entries and entries[:-1] == old["journal"], "JOURNAL_DELTA")
    entry = entries[-1]
    require(
        entry["actor_id"] == actor
        and entry["action"] == action
        and entry["organization_origin_id"] == organization
        and entry["team_id"] == team,
        "JOURNAL_PROVENANCE",
    )


def completion(old, pending, target, actor):
    initial = row(old, "runs", target)
    final = row(pending, "runs", target)
    action = "evaluation_completed"
    if actor != initial["assignee_id"]:
        action += "_by_admin"
    activity(
        old, pending, actor, initial["organization_id"], action, initial["team_id"]
    )
    expected = dict(
        initial,
        state="completed",
        completed_by_id=actor,
        completed_at=final["completed_at"],
        completed_by_name=final["completed_by_name"],
    )
    require(
        expected["completed_at"]
        and expected["completed_by_name"]
        and pending["runs"]
        == [expected if item == initial else item for item in old["runs"]],
        "COMPLETION_DELTA",
    )
    return dict(old, runs=pending["runs"], journal=pending["journal"])


def copy_delta(old, pending, target, actor):
    source = row(old, "versions", target)
    family = row(old, "families", source["family_id"])
    counter = family["next_version"]
    activity(
        old, pending, actor, source["organization_id"], "evaluation_version_created"
    )
    require(
        pending["families"]
        == [
            dict(item, next_version=counter + 1) if item == family else item
            for item in old["families"]
        ],
        "COUNTER_DELTA",
    )
    versions = pending["versions"]
    require(versions and versions[:-1] == old["versions"], "VERSION_DELTA")
    created = versions[-1]
    require(
        created["status"] == "DRAFT"
        and created["family_id"] == family["id"]
        and created["version"] == counter
        and created["name"] == source["name"]
        and created["organization_id"] == source["organization_id"],
        "VERSION_PROVENANCE",
    )
    require(
        [q for q in pending["questions"] if q["evaluation_id"] != created["id"]]
        == old["questions"]
        and question_shape(pending, created["id"]) == question_shape(old, target)
        and question_shape(old, target),
        "QUESTION_DELTA",
    )


def durable(before, after, expected):
    require(
        after["ok"]
        and after["state"] == expected
        and before["queues"] == after["queues"],
        "UNEXPECTED_DURABLE_EFFECT",
    )


def response_facts(body, user):
    shared = body.copy()
    assigned = shared.pop("is_assignee")
    revise = shared.pop("can_revise")
    require(
        assigned is (user.pk == body["assignee_id"])
        and revise
        is bool(
            (user.is_superuser or user.role == "Admin")
            and not body["evaluation_archived"]
        )
        and body["state"] == "completed",
        "ROLE_PROJECTION",
    )
    timestamp = datetime.fromisoformat(body["completed_at"]).astimezone(UTC)
    return {
        "actor": user.pk,
        "run": body["id"],
        "is_assignee": assigned,
        "can_revise": revise,
        "author": body["completed_by_id"],
        "author_name": expurgate("name", body["filled_by"]),
        "completed_at": str(timestamp.replace(tzinfo=None)),
        "provenance_sha256": hashlib.sha256(
            json.dumps(shared, sort_keys=True).encode()
        ).hexdigest(),
    }
