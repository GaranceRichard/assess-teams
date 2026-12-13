"""Reconcile durable note observations without inferring individual commits."""

from inputs import require


def reconcile_scores(before, after, lanes, calls):
    require(after["ok"], "SQLITE_INTEGRITY")
    old = before["state"]
    new = after["state"]
    require(
        old["versions"] == new["versions"] and old["families"] == new["families"],
        "VERSION_PROVENANCE_CHANGED",
    )
    current = {row["id"]: row for row in new["runs"]}
    prior = {row["id"]: row for row in old["runs"]}
    notes = {row["id"]: row for row in new["notes"]}
    lane_by_run = {lane["run"]: lane for lane in lanes}
    latest = {
        row["client"]: row["score"]
        for row in calls
        if row["kind"] == "score" and row["outcome"] == "success"
    }
    for run_id, state in prior.items():
        require(current.get(run_id) == state, "RUN_PROVENANCE_CHANGED")
    for row in old["notes"]:
        expected = dict(row)
        lane = lane_by_run.get(row["run_id"])
        if lane and row["source_question_id"] == lane["question"]:
            expected["score"] = latest.get(lane["alias"], row["score"])
        require(notes.get(row["id"]) == expected, "DURABLE_NOTE_MISMATCH")
    return latest


def note_values(report, lanes):
    if report is None or not report["ok"]:
        return {}
    scores = {
        (row["run_id"], row["source_question_id"]): row["score"]
        for row in report["state"]["notes"]
    }
    return {
        lane["alias"]: scores[lane["run"], lane["question"]]
        for lane in lanes
        if (lane["run"], lane["question"]) in scores
    }


def http_logs(report):
    return (
        {row[0]: row[1:] for row in report["http_logs"]}
        if report and report["ok"]
        else {}
    )


def position(row, bounds):
    if not bounds:
        return "capture_unavailable"
    if row["monotonic"] > bounds[1]["monotonic"]:
        return "started_after_copy"
    if row.get("status") is not None and row["finished"] < bounds[0]["monotonic"]:
        return "response_before_copy"
    return "overlap_or_server_finish_unknown"


def commitment(row, relation, captured_log, states, alternatives):
    if row.get("effect") == "not_dispatched":
        return "not_dispatched"
    if relation == "started_after_copy":
        return "cannot_be_in_copy"
    if states["capture"] is None:
        return "capture_state_unavailable"
    if (
        captured_log
        and captured_log["status"] == 204
        and row["score"] == states["capture"]
        and states["baseline"] != states["capture"]
        and alternatives == 1
    ):
        return "durable_state_and_http_log_correlate"
    return "individual_commit_unresolved"


def log_observation(logs, row, lane):
    correlation = row.get("correlation")
    if not correlation:
        return None
    log = logs.get(correlation.replace("-", ""))
    if not log:
        return None
    status, method, actor, organization, evaluation = log
    if method != "PUT" or actor != lane["actor"] or status != row.get("status"):
        return None
    return {"status": status, "organization": organization, "evaluation": evaluation}


def reconcile_capture(before, after, capture, lanes, calls, *, missing_reason=None):
    captured = capture["inspection"] if capture else None
    states = {
        name: note_values(value, lanes)
        for name, value in (
            ("baseline", before),
            ("capture", captured),
            ("after", after),
        )
    }
    logs_in_copy = http_logs(captured)
    logs_after = http_logs(after)
    bounds = capture["copy"] if capture else None
    lanes_by_alias = {lane["alias"]: lane for lane in lanes}
    counts = {}
    records = []
    for row in calls:
        if row["kind"] != "score":
            continue
        relation = position(row, bounds)
        if relation != "started_after_copy" and row.get("effect") != "not_dispatched":
            key = (row["client"], row["score"])
            counts[key] = counts.get(key, 0) + 1
        records.append((row, relation))
    writes = []
    for row, relation in records:
        alias, score = row["client"], row["score"]
        lane = lanes_by_alias[alias]
        durable = {name: scores.get(alias) for name, scores in states.items()}
        alternatives = counts.get((alias, score), 0)
        captured_log = log_observation(logs_in_copy, row, lane)
        writes.append(
            {
                "client": alias,
                "cycle": row["cycle"],
                "run": lane["run"],
                "requested_score": score,
                "outcome": row["outcome"],
                "correlation": row.get("correlation"),
                "position": relation,
                "http_log_in_copy": captured_log,
                "http_log_after": log_observation(logs_after, row, lane),
                "durable_notes": durable,
                "compatible_attempts": alternatives,
                "observation": commitment(
                    row, relation, captured_log, durable, alternatives
                ),
                "exact_commit_position": "not_dispatched"
                if row.get("effect") == "not_dispatched"
                else "undetermined",
            }
        )
    anchor = (
        {key: value for key, value in capture.items() if key != "inspection"}
        if capture
        else None
    )
    return {
        "capture": anchor,
        "capture_unavailable_reason": missing_reason if not capture else None,
        "durable_notes": states,
        "writes": writes,
        "method": "immutable_sqlite_state_and_persisted_http_logs",
        "exact_capture_point": "undetermined",
    }
