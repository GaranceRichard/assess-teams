"""Durable effects recorded by the same protected inspector as closed copies."""

from cases import PAIRS
from inputs import require


def check_post_state(case, before, after, data):
    require(after["ok"], "SQLITE_INTEGRITY")
    old, new = before["state"], after["state"]
    compare_versions(case, old, new, data)
    if case in {
        "write_busy",
        "commit_rollback",
        "api_commit_rollback",
        "stop_transaction",
    }:
        require(old == new and before["queues"] == after["queues"], "PARTIAL_EFFECT")
    if case in {"smtp_busy", "stop_smtp"}:
        job = data["email_job"].replace("-", "").lower()
        jobs = {row["id"]: row for row in new["intentions"]}
        require(
            jobs[job]["state"] == "sending" and jobs[job]["attempts"] == 1,
            "SMTP_RESERVATION_CHANGED",
        )
    if case in {
        "double_finalize",
        "finalize_score",
        "stale_score",
        "score_finalize",
        "copy_finalize",
    }:
        run = next(row for row in new["runs"] if row["id"] == data["run"])
        require(
            run["state"] == "completed"
            and run["completed_by_id"]
            and run["completed_at"],
            "COMPLETION_PROVENANCE",
        )
        journal_ids = {row["id"] for row in old["journal"]}
        completions = [
            row
            for row in new["journal"]
            if row["id"] not in journal_ids
            and row["action"]
            in {"evaluation_completed", "evaluation_completed_by_admin"}
        ]
        require(
            len(completions) == 1
            and completions[0]["actor_id"] == run["completed_by_id"],
            "DOUBLE_COMPLETION_EFFECT",
        )
    if case in {
        name
        for name in PAIRS
        if PAIRS[name][0]
        in {"deactivate", "demote", "detach", "delete", "put_deactivate"}
    }:
        users = {row["id"]: row for row in new["users"]}
        members = [
            users[row["user_id"]]
            for row in new["members"]
            if row["organization_id"] == data["organization"]
        ]
        require(
            sum(row["is_active"] and row["role"] == "Admin" for row in members) == 1,
            "LAST_ADMIN_INVARIANT",
        )


def compare_versions(case, old, new, data):
    expected_copies = {
        "copy_finalize": 1,
        "double_copy": 2,
        "copy_validate": 1,
        "validate_copy_archived": 1,
        "copy_edit": 1,
        "writer_timeout": 1,
    }
    validates = {
        "copy_validate",
        "validate_copy_archived",
        "double_validate",
        "validate_edit",
    }
    if case not in expected_copies and case not in validates and case != "stale_copy":
        return
    before = {version["id"]: version for version in old["versions"]}
    after = {version["id"]: version for version in new["versions"]}
    source = data["evaluation"]
    family = before[source]["family_id"]
    previous = next(
        row["next_version"] for row in old["families"] if row["id"] == family
    )
    current = next(
        row["next_version"] for row in new["families"] if row["id"] == family
    )
    created = [row for key, row in after.items() if key not in before]
    count = expected_copies.get(case, 0)
    require(len(created) == count and current == previous + count, "VERSION_COUNTER")
    require(
        sorted(row["version"] for row in created) == list(range(previous, current)),
        "COPY_VERSION_SEQUENCE",
    )
    if case == "stale_copy":
        require(set(before) - set(after) == {source}, "STALE_COPY_EFFECT")
        return
    require(set(before) <= set(after), "HISTORICAL_VERSION_LOST")
    if case in validates:
        require(after[source]["status"] == "VALIDATED", "VERSION_NOT_VALIDATED")
        require(
            sum(
                row["status"] == "VALIDATED" and row["family_id"] == family
                for row in after.values()
            )
            == 1,
            "ACTIVE_VERSION_UNIQUENESS",
        )
    copied_from = data["original"] if case == "validate_copy_archived" else source
    for target in created:
        require(
            target["status"] == "DRAFT"
            and target["family_id"] == family
            and target["name"] == after[copied_from]["name"],
            "COPY_PROVENANCE",
        )
        require(
            question_shape(new, target["id"]) == question_shape(new, copied_from),
            "COPY_QUESTIONS_CHANGED",
        )


def question_shape(snapshot, version):
    return sorted(
        (item["index"], item["lineage_id"], item["name"], item["appreciation_markers"])
        for item in snapshot["questions"]
        if item["evaluation_id"] == version
    )
