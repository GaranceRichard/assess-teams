import json
from pathlib import Path

import pytest

from tests.distribution_database_helpers import DISTRIBUTION


@pytest.fixture
def http_tool(monkeypatch):
    monkeypatch.syspath_prepend(str(DISTRIBUTION))
    import diagnostic_http

    return diagnostic_http


class Responses:
    def __init__(self, responses):
        self.responses = responses

    def get(self, path, media_types, limit):
        return self.responses[path]


def test_health_requires_success_from_application_and_database(http_tool):
    probe = Responses({"/api/health/": b'{"status":"ok","database":"ok"}'})
    http_tool.check_health(probe)
    probe.responses["/api/health/"] = b'{"status":"ok","database":"unavailable"}'
    with pytest.raises(ValueError):
        http_tool.check_health(probe)


def test_schema_requires_a_valid_openapi_document_with_real_operations(http_tool):
    from jsonschema import ValidationError

    operation = {"responses": {"200": {"description": "success"}}}
    schema = {
        "openapi": "3.0.3",
        "info": {"title": "Assess teams", "version": "0.0.0"},
        "paths": {
            "/api/health/": {"get": operation},
            "/api/session/login/": {"post": operation},
        },
    }
    route = "/api/schema/?format=json"
    probe = Responses({route: json.dumps(schema).encode()})
    http_tool.check_schema(probe)
    del schema["paths"]["/api/health/"]
    probe.responses[route] = json.dumps(schema).encode()
    with pytest.raises(ValueError):
        http_tool.check_schema(probe)
    del schema["info"]
    probe.responses[route] = json.dumps(schema).encode()
    with pytest.raises(ValidationError):
        http_tool.check_schema(probe)


def test_frontend_rejects_spa_fallback_on_a_bundle_route(http_tool, tmp_path):
    assets = tmp_path / "assets"
    assets.mkdir()
    index, bundle = b"<html><body></body></html>", b"document.body.hidden = false"
    (tmp_path / "index.html").write_bytes(index)
    (assets / "app.js").write_bytes(bundle)
    probe = Responses({"/": index, "/evaluations": index, "/assets/app.js": bundle})
    http_tool.check_frontend(probe, tmp_path)
    probe.responses["/assets/app.js"] = index
    with pytest.raises(ValueError):
        http_tool.check_frontend(probe, tmp_path)


def test_static_requires_local_swagger_admin_and_drf(http_tool, tmp_path):
    dependencies, static = tmp_path / "site-packages", tmp_path / "static"
    routes = {}
    swagger = ["/static/swagger-ui/" + name for name in http_tool.SWAGGER]
    for route in swagger:
        routes[route] = route.encode()
        target = static / "swagger-ui" / Path(route).name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(routes[route])
    routes["/api/docs/"] = " ".join(swagger).encode()
    routes["/admin/login/"] = b'<link rel="stylesheet" href="/static/admin/css/base.css">'
    for name, module in http_tool.DJANGO_STATIC.items():
        target = dependencies / module / "static" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        routes["/static/" + name] = b"body { display: block; }"
        target.write_bytes(routes["/static/" + name])
    probe = Responses(routes)
    http_tool.check_static(probe, static, dependencies)
    routes["/static/rest_framework/css/bootstrap.min.css"] = b"wrong content"
    with pytest.raises(ValueError):
        http_tool.check_static(probe, static, dependencies)


def test_https_does_not_follow_redirects(http_tool, monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace

    observed = []

    def connection(*args, **kwargs):
        return SimpleNamespace(
            request=lambda method, path, headers: observed.append((method, path, headers)),
            getresponse=lambda: nullcontext(SimpleNamespace(status=302)),
            close=lambda: observed.append("closed"),
        )

    monkeypatch.setattr(http_tool, "HTTPSConnection", connection)
    probe = http_tool.HttpsProbe("https://assess.example:8443")
    with pytest.raises(ValueError):
        http_tool.check_health(probe)
    assert observed == [("GET", "/api/health/", {"Accept-Encoding": "identity"}), "closed"]
