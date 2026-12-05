"""Check the explicit HTTPS service without redirects, proxies or credentials."""

import json
import ssl
from http.client import HTTPSConnection
from importlib.resources import files
from urllib.parse import quote, urlsplit

from jsonschema import validate
from package_common import require

HTML = {"text/html"}
MEDIA_TYPES = {
    ".css": {"text/css"},
    ".html": HTML,
    ".js": {"application/javascript", "text/javascript"},
    ".png": {"image/png"},
}
SWAGGER = (
    "swagger-ui.css",
    "swagger-ui-bundle.js",
    "swagger-ui-standalone-preset.js",
    "favicon-32x32.png",
)
DJANGO_STATIC = {
    "admin/css/base.css": "django/contrib/admin",
    "rest_framework/css/bootstrap.min.css": "rest_framework",
}


class HttpsProbe:
    def __init__(self, origin, ca_file=None):
        url = urlsplit(origin)
        self.hostname, self.port = url.hostname, url.port
        self.context = ssl.create_default_context(cafile=ca_file)

    def get(self, path, media_types, limit):
        connection = HTTPSConnection(self.hostname, self.port, timeout=5, context=self.context)
        try:
            connection.request("GET", path, headers={"Accept-Encoding": "identity"})
            with connection.getresponse() as response:
                require(response.status == 200, "Unexpected HTTP status")
                require(
                    not media_types or response.headers.get_content_type() in media_types,
                    "Unexpected media type",
                )
                body = response.read(limit + 1)
                require(len(body) <= limit, "Response too large")
                return body
        finally:
            connection.close()


def check_health(probe):
    body = probe.get("/api/health/", {"application/json"}, 4096)
    require(json.loads(body) == {"status": "ok", "database": "ok"}, "Health unavailable")


def check_schema(probe):
    body = probe.get(
        "/api/schema/?format=json",
        {"application/json", "application/vnd.oai.openapi+json"},
        8 * 1024 * 1024,
    )
    schema = json.loads(body)
    major = ".".join(schema["openapi"].split(".")[:2])
    require(major in {"3.0", "3.1"}, "Unknown OpenAPI version")
    spec = files("drf_spectacular.validation").joinpath(
        f"openapi_{major.replace('.', '_')}_schema.json"
    )
    validate(schema, json.loads(spec.read_text(encoding="utf-8")))
    for path, method in (("/api/health/", "get"), ("/api/session/login/", "post")):
        require(method in schema["paths"].get(path, {}), "Missing OpenAPI operation")


def check_served_file(probe, route, file):
    expected = file.read_bytes()
    actual = probe.get(quote(route), MEDIA_TYPES.get(file.suffix), len(expected))
    require(actual == expected, "Unexpected asset content")


def check_frontend(probe, frontend):
    index = frontend / "index.html"
    check_served_file(probe, "/", index)
    check_served_file(probe, "/evaluations", index)
    assets = sorted(file for file in (frontend / "assets").rglob("*") if file.is_file())
    require(any(file.suffix == ".js" for file in assets), "Missing frontend bundle")
    for file in assets:
        check_served_file(probe, "/" + file.relative_to(frontend).as_posix(), file)


def check_static(probe, static, dependencies):
    docs = probe.get("/api/docs/", HTML, 256 * 1024)
    for name in SWAGGER:
        route = "/static/swagger-ui/" + name
        require(route.encode() in docs, "Missing Swagger resource reference")
        check_served_file(probe, route, static / "swagger-ui" / name)
    admin = probe.get("/admin/login/", HTML, 256 * 1024)
    require(b"/static/admin/css/base.css" in admin, "Missing admin stylesheet reference")
    for name, module in DJANGO_STATIC.items():
        check_served_file(probe, "/static/" + name, dependencies / module / "static" / name)
