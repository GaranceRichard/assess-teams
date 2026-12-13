"""The five canonical sequential calls, one cycle per second per Coach."""

import signal
import time

from http_client import Session, action, start_event, utc
from inputs import label, positive_id, read_json, require, under
from peers import emit, receive

SCORES = (0, 5, 10)


def requests(lane, score):
    run = lane["run"]
    question = lane["question"]
    family = lane["family"]
    version = lane["results_version"]
    return (
        ("dashboard", "GET", "/api/dashboard/", 200, None),
        ("list", "GET", "/api/evaluations/", 200, None),
        ("detail", "GET", f"/api/evaluations/{run}/", 200, None),
        (
            "results",
            "GET",
            f"/api/results/families/{family}/?evaluation_id={version}",
            200,
            None,
        ),
        (
            "score",
            "PUT",
            f"/api/evaluations/{run}/responses/{question}/",
            204,
            {"score": score},
        ),
    )


def lanes_from(plan, permit, level):
    lanes = plan["clients"]
    require(level in {1, 2, 4} and len(lanes) == 4, "FOUR_FICTITIOUS_COACHS_REQUIRED")
    for lane in lanes:
        label(lane["alias"])
        for key in ("actor", "run", "question", "family", "results_version"):
            positive_id(lane[key])
        require(
            under(permit.root, lane["credentials"]).is_file(),
            "PRIVATE_CREDENTIALS_MISSING",
        )
    for key in ("alias", "actor", "run"):
        require(len({lane[key] for lane in lanes}) == 4, "CLIENTS_MUST_BE_DISTINCT")
    return lanes[:level]


def verify_initial(lanes, state):
    runs = {run["id"]: run for run in state["runs"]}
    teams = set()
    for lane in lanes:
        run = runs[lane["run"]]
        require(
            run["assignee_id"] == lane["actor"] and run["state"] == "in_progress",
            "LOAD_RUN_ASSIGNMENT",
        )
        teams.add(run["team_id"])
        notes = sorted(
            (row for row in state["notes"] if row["run_id"] == run["id"]),
            key=lambda row: row["index"],
        )
        require(
            len(notes) == 2
            and notes[0]["source_question_id"] == lane["question"]
            and [row["score"] for row in notes] == [5, None],
            "INITIAL_NOTE_VALUES",
        )
    require(len(teams) == len(lanes), "TEAMS_MUST_BE_DISTINCT")


def wait_until(channel, deadline):
    return not channel.poll(max(0, deadline - time.monotonic()))


def run_cycles(channel, session, lane, gate, windows):
    start, measured, end = windows
    if not wait_until(channel, start):
        return
    cycle = 0
    while time.monotonic() < end:
        cycle_started = time.monotonic()
        score = SCORES[cycle % len(SCORES)]
        for kind, method, path, expected, payload in requests(lane, score):
            event = start_event(
                kind, lane["alias"], cycle, "measure", score if payload else None
            )
            if event["monotonic"] >= end or channel.poll(0) or gate.is_set():
                return
            if event["monotonic"] < measured:
                event["phase"] = "warmup"
            channel.send(event)
            if gate.is_set():
                result = {"outcome": "stopped_before_transport"}
            else:
                result = action(session, method, path, expected, payload)
            finish = time.monotonic()
            if result["outcome"] != "success":
                gate.set()
            channel.send(
                dict(
                    event,
                    **result,
                    event="call",
                    finished=finish,
                    finished_utc=utc(),
                    elapsed_ms=round((finish - event["monotonic"]) * 1000, 3),
                )
            )
            if result["outcome"] != "success":
                return
        cycle += 1
        if not wait_until(channel, min(cycle_started + 1, end)):
            return


def worker(channel, permit, ca_file, lane, gate):
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    session = Session(permit, ca_file)
    credentials = read_json(under(permit.root, lane["credentials"]))
    require(set(credentials) == {"username", "password"}, "CREDENTIAL_FORMAT")
    session.authenticate(credentials, lane["actor"])
    del credentials
    emit(channel, "ready", client=lane["alias"])
    run_cycles(channel, session, lane, gate, receive(channel, 180))
    emit(channel, "done", client=lane["alias"])
