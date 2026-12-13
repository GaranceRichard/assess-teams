"""Fixed, expurgated projections shared by the recipe dossiers."""

import hashlib

# Each descriptor declares the only fields the instrument can read or report.
TABLES = {
    "organizations": ("identities_organization", "id, name", "id"),
    "members": (
        "identities_organization_users",
        "id, organization_id, user_id",
        "organization_id",
    ),
    "users": (
        "identities_user",
        "id, role, is_active, is_superuser",
        """
        id IN (SELECT user_id FROM identities_organization_users WHERE organization_id""",
    ),
    "teams": ("teams_team", "id, organization_id, name, is_active", "organization_id"),
    "team_coaches": (
        "teams_team_coaches",
        "id, team_id, user_id",
        """
        team_id IN (SELECT id FROM teams_team WHERE organization_id""",
    ),
    "families": (
        "assessments_evaluationfamily",
        "id, organization_id, name, next_version",
        "organization_id",
    ),
    "versions": (
        "assessments_evaluation",
        '"id", organization_id, family_id, version, "index", name, status',
        "organization_id",
    ),
    "questions": (
        "assessments_question",
        'id, evaluation_id, lineage_id, "index", name, appreciation_markers',
        "evaluation_id IN (SELECT id FROM assessments_evaluation WHERE organization_id",
    ),
    "schedules": (
        "assessments_evaluationschedule",
        (
            "id, team_id, evaluation_id, assignee_id, mode, first_due_date, next_due_date, "
            "requires_reassignment"
        ),
        "team_id IN (SELECT id FROM teams_team WHERE organization_id",
    ),
    "runs": (
        "assessments_evaluationrun",
        (
            "id, schedule_id, due_date, organization_id, organization_name, team_id, team_name, "
            "evaluation_id, evaluation_name, assignee_id, assignee_name, state, "
            "completed_by_id, completed_by_name, completed_at, revised_by_id, revised_by_name, revised_at"
        ),
        "organization_id",
    ),
    "notes": (
        "assessments_evaluationrunquestion",
        'id, run_id, source_question_id, lineage_id, "index", text, score, appreciation_markers',
        "run_id IN (SELECT id FROM assessments_evaluationrun WHERE organization_id",
    ),
    "journal": (
        "journals_activityentry",
        (
            "id, created_at, organization_id, organization_origin_id, organization_name, actor_id, "
            "actor_name, team_id, team_name, target_user_id, target_user_name, action, description"
        ),
        "organization_origin_id",
    ),
    "intentions": (
        "notifications_emailnotification",
        (
            "id, schedule_id, user_id, organization_id, team_id, evaluation_id, state, attempts, "
            "next_attempt_at, created_at, claimed_at, sent_at, invitation, schedule_notification"
        ),
        "organization_id",
    ),
}
LABELS = {
    "name",
    "text",
    "description",
    "appreciation_markers",
    "organization_name",
    "team_name",
    "actor_name",
    "target_user_name",
    "assignee_name",
    "evaluation_name",
    "completed_by_name",
    "revised_by_name",
}
FILES = ("notifications_emailnotification", "identities_passwordresetdelivery")


def expurgate(field, value):
    if field not in LABELS or value in ("", None):
        return value
    return hashlib.sha256(value.encode()).hexdigest()


def project(connection, organizations):
    markers = ", ".join("?" for _ in organizations)
    reports = {}
    for name, (table, columns, scope) in TABLES.items():
        subquery = ")" if "SELECT" in scope else ""
        cursor = connection.execute(
            f"SELECT {columns} FROM {table} WHERE {scope} IN ({markers}){subquery} ORDER BY id",
            organizations,
        )
        fields = [item[0] for item in cursor.description]
        reports[name] = [
            {
                field: expurgate(field, value)
                for field, value in zip(fields, row, strict=True)
            }
            for row in cursor
        ]
    return reports


def queues(connection):
    reports = {}
    for table in FILES:
        rows = connection.execute(
            f"SELECT state, COUNT(*), MIN(created_at), MIN(next_attempt_at) FROM {table} "
            "GROUP BY state ORDER BY state"
        )
        reports[table] = [
            {
                "state": state,
                "count": count,
                "oldest_created_utc": created,
                "oldest_due_utc": due,
            }
            for state, count, created, due in rows
        ]
    return reports


def correlations(connection, identifiers):
    rows = []
    for correlation in identifiers:
        rows.extend(
            connection.execute(
                "SELECT correlation_id, status_code, method, actor_id, organization_origin_id, "
                "evaluation_id FROM journals_logentry WHERE correlation_id = ?",
                (correlation,),
            )
        )
    return rows
