"""Run the candidate's HTTP views in a transient, authenticated Django peer."""

import hashlib
import json
import logging
from contextlib import ExitStack
from unittest.mock import patch

from boundaries import Boundaries, ContentionLog, observe_smtp, observe_source
from http_client import BUSY_MESSAGE, correlation
from inputs import (
    https_origin,
    positive_id,
    read_json,
    require,
    under,
)
from inspect_db import configure_django
from peers import emit, receive
from tec09_boundaries import CASES, TransactionProbe
from tec09_effects import response_facts


def client_session(permit, actor):
    from django.test import Client

    secure = https_origin(permit.origin).netloc
    client = Client(
        enforce_csrf_checks=True, HTTP_HOST=secure, HTTP_ORIGIN=permit.origin
    )
    credentials = read_json(under(permit.root, actor["credentials"]))
    require(set(credentials) == {"username", "password"}, "CREDENTIAL_FORMAT")
    lead = client.get("/api/session/", secure=True)
    require(lead.status_code == 403 and "csrftoken" in client.cookies, "CSRF_BOOTSTRAP")
    login = client.post(
        "/api/session/login/",
        json.dumps(credentials),
        content_type="application/json",
        secure=True,
        HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value,
    )
    require(login.status_code == 200, "LOGIN_REFUSED")
    user = client.get("/api/session/", secure=True)
    require(
        user.status_code == 200 and user.json()["id"] == positive_id(actor["id"]),
        "SESSION_IDENTITY",
    )
    return client


def app_peer(channel, permit, backend, dependencies, actor, operation, hold):
    connection = configure_django(permit, backend, dependencies)
    from config.sqlite_contention import is_sqlite_busy, worker_contention
    from django.db import OperationalError, connections

    logger = logging.getLogger("config.sqlite_contention")
    logs = ContentionLog(channel, connection, hold)
    try:
        session = client_session(permit, actor) if actor else None
        emit(channel, "ready")
        receive(channel, 120, "go")
        permit.check_database()
        boundary = (
            TransactionProbe(channel, connection, hold, permit)
            if hold in CASES
            else Boundaries(channel, connection, hold)
        )
        logger.addHandler(logs)
        with ExitStack() as stack:
            observe_smtp(stack, channel, connection, hold)
            if hold == "double_finalize":
                boundary.observe_reads(stack)
            if hold == "source":
                observe_source(stack, channel)
            stack.enter_context(connection.execute_wrapper(boundary.sql))
            stack.enter_context(
                patch.object(
                    connection, "commit", boundary.observe_commit(connection.commit)
                )
            )
            stack.enter_context(
                patch.object(
                    connection,
                    "rollback",
                    boundary.observe_rollback(connection.rollback),
                )
            )
            try:
                result = perform(
                    session, operation, hold in {"double_finalize", "repeat_finalize"}
                )
            except OperationalError as error:
                require(is_sqlite_busy(error), "UNEXPECTED_SQLITE_ERROR")
                worker_contention(error, operation[0])
                result = {"status": 1, "busy": True}
        emit(channel, "result", **result)
    finally:
        logger.removeHandler(logs)
        connections.close_all()


def perform(session, operation, check_completion=False):
    kind, *parameters = operation
    if kind == "http":
        method, path, payload = parameters
        result = session.generic(
            method,
            path,
            json.dumps(payload) if payload is not None else "",
            content_type="application/json",
            secure=True,
            HTTP_X_CSRFTOKEN=session.cookies["csrftoken"].value,
        )
        body = (
            result.json()
            if result.headers.get("Content-Type", "").startswith("application/json")
            else {}
        )
        detail = body.get("detail") if isinstance(body, dict) else None
        facts = (
            response_facts(body, result.wsgi_request.user)
            if check_completion and result.status_code == 200
            else {}
        )
        return {
            **facts,
            "status": result.status_code,
            "busy": detail == BUSY_MESSAGE,
            "correlation": correlation(result.headers.get("X-Correlation-ID")),
            "completion_sha256": (
                hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
                if path.endswith("/finalize/") and result.status_code == 200
                else None
            ),
        }
    if kind == "password":
        from identities.application.password_delivery import deliver_password_email

        return {
            "status": 0,
            "value": deliver_password_email(parameters[0]),
            "busy": False,
        }
    if kind == "due":
        from assessments.application.schedule_notifications import deliver_due_schedule
        from assessments.models import EvaluationSchedule
        from django.utils import timezone

        schedule = EvaluationSchedule.objects.get(pk=parameters[0])
        return {
            "status": 0,
            "value": deliver_due_schedule(schedule, timezone.localdate()),
            "busy": False,
        }
    require(kind == "email", "UNKNOWN_WORKER")
    from notifications.delivery import deliver_email

    return {"status": 0, "value": deliver_email(parameters[0]), "busy": False}
