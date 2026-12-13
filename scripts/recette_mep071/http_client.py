"""HTTPS with verified TLS, fixed destinations and one private cookie jar per client."""

import http.client
import json
import socket
import ssl
import time
import uuid
from datetime import UTC, datetime
from http.cookies import SimpleCookie

from inputs import https_origin, require

BUSY_MESSAGE = "La base est occupée. Veuillez réessayer dans quelques instants."
BODY_LIMIT = 8 * 1024 * 1024
CALL_TIMEOUT = 30


def utc():
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def correlation(value):
    try:
        return str(uuid.UUID(value)) if value else None
    except ValueError:
        return None


class PrivateHTTPS(http.client.HTTPSConnection):
    def __init__(self, origin, address, context, timeout):
        super().__init__(origin.hostname, origin.port, context=context, timeout=timeout)
        self.address = address

    def connect(self):
        raw = socket.create_connection((self.address, self.port), self.timeout)
        try:
            self.sock = self._context.wrap_socket(raw, server_hostname=self.host)
        except BaseException:
            raw.close()
            raise


class Session:
    def __init__(self, permit, ca_file):
        self.origin = https_origin(permit.origin)
        self.address = permit.address
        self.context = ssl.create_default_context(
            cafile=str(ca_file) if ca_file else None
        )
        self.cookies = {}

    def request(self, method, path, payload=None, *, timeout=CALL_TIMEOUT):
        require(path.startswith("/api/") and not path.startswith("//"), "REQUEST_PATH")
        headers = {"Accept": "application/json", "Origin": self.origin.geturl()}
        if self.cookies:
            headers["Cookie"] = "; ".join(
                f"{key}={value}" for key, value in self.cookies.items()
            )
        if method in {"POST", "PUT", "PATCH", "DELETE"}:
            headers["X-CSRFToken"] = self.cookies.get("csrftoken", "")
        body = None
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        connection = PrivateHTTPS(self.origin, self.address, self.context, timeout)
        try:
            connection.request(method, path, body, headers)
            response = connection.getresponse()
            for key, value in response.getheaders():
                if key.lower() != "set-cookie":
                    continue
                for name, cookie in SimpleCookie(value).items():
                    if name in {"csrftoken", "sessionid"} and cookie["secure"]:
                        self.cookies[name] = cookie.coded_value
            raw = response.read(BODY_LIMIT + 1)
            require(len(raw) <= BODY_LIMIT, "HTTP_BODY_LIMIT")
            document = (
                json.loads(raw)
                if raw
                and response.getheader("Content-Type", "").startswith(
                    "application/json"
                )
                else None
            )
            return (
                response.status,
                document,
                correlation(response.getheader("X-Correlation-ID")),
            )
        finally:
            connection.close()

    def authenticate(self, credentials, identity, role="Coach"):
        status, _, _ = self.request("GET", "/api/session/")
        require(
            status in {200, 403} and self.cookies.get("csrftoken"), "CSRF_BOOTSTRAP"
        )
        status, _, _ = self.request("POST", "/api/session/login/", credentials)
        require(status == 200 and self.cookies.get("sessionid"), "LOGIN_REFUSED")
        status, user, _ = self.request("GET", "/api/session/")
        require(
            status == 200 and user["id"] == identity and user["role"] == role,
            "SESSION_IDENTITY",
        )


def issue(status, body, expected):
    if status == expected:
        return "success"
    if status == 500 and isinstance(body, dict) and body.get("detail") == BUSY_MESSAGE:
        return "busy"
    if status in {400, 403, 404, 409}:
        return "business_refusal"
    return "unexpected_error"


def action(session, method, path, expected, payload):
    try:
        status, body, request_id = session.request(method, path, payload)
        return {
            "status": status,
            "outcome": issue(status, body, expected),
            "correlation": request_id,
        }
    except TimeoutError:
        return {"outcome": "timeout"}
    except (OSError, ValueError, http.client.HTTPException):
        return {"outcome": "unexpected_error"}


def start_event(kind, alias, cycle, phase, score=None):
    return {
        "event": "start",
        "kind": kind,
        "client": alias,
        "cycle": cycle,
        "phase": phase,
        "utc": utc(),
        "monotonic": time.monotonic(),
        "score": score,
    }
