"""Scenario names and exact candidate operations for TEC-08/09/12."""

from inputs import positive_id, require

# (first operation, second operation, first status, second status, synchronization)
PAIRS = {
    "double_finalize": ("finalize", "finalize", 200, 500, "busy"),
    "finalize_score": ("finalize", "score", 200, 500, "busy"),
    "score_finalize": ("score", "finalize", 204, 500, "busy"),
    "stale_score": ("finalize", "score", 200, 400, "serial"),
    "copy_finalize": ("finalize", "copy", 200, 201, "wait"),
    "double_copy": ("copy", "copy", 201, 201, "wait"),
    "copy_validate": ("validate", "copy", 200, 201, "wait"),
    "validate_copy_archived": ("validate", "copy_original", 200, 201, "wait"),
    "double_validate": ("validate", "validate", 200, 400, "wait"),
    "validate_edit": ("validate", "edit", 200, 400, "wait"),
    "copy_edit": ("edit", "copy", 200, 201, "wait"),
    "stale_copy": ("remove_source", "copy", 204, 404, "source"),
    "double_deactivate": ("deactivate", "deactivate", 200, 400, "wait"),
    "double_demote": ("demote", "demote", 200, 400, "wait"),
    "deactivate_demote": ("deactivate", "demote", 200, 400, "wait"),
    "detach_deactivate": ("detach", "deactivate", 200, 400, "wait"),
    "delete_demote": ("delete", "demote", 204, 400, "wait"),
    "put_deactivate_demote": ("put_deactivate", "demote", 200, 400, "wait"),
    "compatible_admins": ("deactivate", "deactivate", 200, 200, "wait"),
    "writer_timeout": ("copy", "copy", 201, 500, "busy"),
}


def api(kind, data):
    if kind in {"finalize", "score"}:
        run = positive_id(data["run"])
        path = f"/api/evaluations/{run}/"
        if kind == "finalize":
            return "http", "POST", path + "finalize/", {}
        question = positive_id(data["question"])
        return "http", "PUT", path + f"responses/{question}/", {"score": 9}
    if kind in {"copy", "copy_original", "validate", "edit", "remove_source"}:
        version = positive_id(
            data["original" if kind == "copy_original" else "evaluation"]
        )
        path = f"/api/admin/evaluations/{version}/"
        if kind.startswith("copy"):
            return "http", "POST", path + "versions/", {}
        if kind == "validate":
            return "http", "POST", path + "validate/", {}
        if kind == "edit":
            return "http", "PUT", path, {"name": "Recette MEP-071"}
        return "http", "DELETE", path, None
    if kind in {"create_team", "detach"}:
        org = positive_id(data["organization"])
        path = f"/api/admin/organizations/{org}/"
        if kind == "create_team":
            return (
                "http",
                "POST",
                path + "teams/",
                {"name": "Équipe fictive MEP-071", "coach_ids": []},
            )
        return (
            "http",
            "PUT",
            path + "members/",
            {"user_ids": list(map(positive_id, data["members"]))},
        )
    if kind == "archive":
        return "http", "DELETE", f"/api/admin/teams/{positive_id(data['team'])}/", None
    target = positive_id(data["target"])
    path = f"/api/admin/users/{target}/"
    if kind == "deactivate":
        return "http", "POST", path + "deactivate/", {}
    if kind == "delete":
        return "http", "DELETE", path, None
    require(kind in {"demote", "put_deactivate"}, "UNKNOWN_API_ACTION")
    require(
        data["email"].rsplit("@", 1)[-1].lower().endswith(".test"),
        "FICTIONAL_EMAIL_REQUIRED",
    )
    changes = {"role": "Coach"} if kind == "demote" else {"is_active": False}
    return (
        "http",
        "PUT",
        path,
        {"identifier": data["identifier"], "email": data["email"], **changes},
    )
