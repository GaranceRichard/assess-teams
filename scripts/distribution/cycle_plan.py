"""Build immutable Task Scheduler actions from an initialized MEP-061 installation."""

import hashlib
import json
import os
import subprocess
from datetime import datetime, timedelta
from ipaddress import ip_address, ip_network
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from diagnostic_runtime import check_runtime
from installation_diagnostic import check_components, prepared_configuration
from installation_plan import overlaps, verify_package
from package_common import require

SERVICES = ("api", "frontend")
DELIVERY = ("notifications", "password-resets")
WORKERS = (*DELIVERY, "due")
COMPONENTS = (*SERVICES, *WORKERS)


def validate_installation(configuration, identity, admission):
    document = prepared_configuration(configuration)
    paths = document["paths"]
    release = paths["releases"] / identity["manifestSha256"]
    verify_package(
        release / "package",
        identity["manifestSha256"],
        identity["sourceCommit"],
        runtime=paths["runtime"],
        admission=(admission, identity["runtimeAdmissionSha256"]),
    )
    check_components(release, identity, paths)
    failure = check_runtime(
        release / "package/backend",
        release / "site-packages",
        configuration,
        document["sqlite"]["file"],
        paths["runtime"] / "python.exe",
    )
    require(failure is None, f"runtime-{failure}")
    return document, release


def check_timezone(zone, now):
    # The native daily trigger uses local wall time. Compare both DST transitions.
    reference = ZoneInfo(zone)
    for hour in range(400 * 24):
        instant = now + timedelta(hours=hour)
        host_time = datetime.fromtimestamp(instant.timestamp())
        if host_time != instant.astimezone(reference).replace(tzinfo=None):
            raise ValueError("scheduler-timezone")


def route(paths, *handlers):
    return {"match": [{"path": paths}], "handle": handlers, "terminal": True}


def frontend_config(document, admin, workspace):
    paths, http, services = (document[key] for key in ("paths", "http", "services"))
    origin = urlsplit(http["origin"])
    frontend = {"handler": "file_server", "root": str(paths["frontend"])}
    routes = [
        route(
            ["/api", "/api/*", "/admin", "/admin/*"],
            {
                "handler": "reverse_proxy",
                "upstreams": [{"dial": f"{services['api_host']}:{services['api_port']}"}],
            },
        ),
        route(
            ["/static/*"],
            {"handler": "rewrite", "strip_path_prefix": "/static"},
            {"handler": "file_server", "root": str(paths["static"])},
        ),
        route(["/assets/*"], frontend),
        {
            "match": [
                {
                    "file": {
                        "root": str(paths["frontend"]),
                        "try_files": ["{http.request.uri.path}", "/index.html"],
                    }
                }
            ],
            "handle": [{"handler": "rewrite", "uri": "{http.matchers.file.relative}"}, frontend],
        },
    ]
    return {
        "admin": {"listen": admin, "config": {"persist": False}},
        "storage": {"module": "file_system", "root": str(workspace)},
        "apps": {
            "tls": {
                "certificates": {
                    "load_files": [
                        {
                            "certificate": str(http["certificate_file"]),
                            "key": str(http["private_key_file"]),
                        }
                    ]
                }
            },
            "http": {
                "servers": {
                    "mess": {
                        "listen": [f":{origin.port or 443}"],
                        "protocols": ["h1", "h2"],
                        "automatic_https": {"disable": True},
                        "tls_connection_policies": [{}],
                        "routes": [
                            {
                                "match": [{"host": [origin.hostname]}],
                                "handle": [{"handler": "subroute", "routes": routes}],
                                "terminal": True,
                            },
                            {"handle": [{"handler": "static_response", "status_code": 400}]},
                        ],
                    }
                }
            },
        },
    }


def make_plan(document, configuration, release, identity, state, frontend_account, now):
    paths, http, services = (document[key] for key in ("paths", "http", "services"))
    database = document["sqlite"]["file"]
    require(services["api_host"] == "127.0.0.1", "api-loopback")
    require(
        any(ip_address("127.0.0.1") in net for net in map(ip_network, http.get("proxies", []))),
        "proxy-pair",
    )
    require(
        frontend_account and frontend_account.casefold() != services["account"].casefold(),
        "frontend-identity",
    )
    require(60 <= services["delivery_seconds"] <= 2678400, "scheduler-interval")
    check_timezone(services["timezone"], now)
    require(
        all(
            not overlaps(state, path)
            for path in (*paths.values(), configuration, *document["secrets"].values())
        ),
        "control-path-overlap",
    )
    caddy_dir = state / "frontend"
    socket_path = caddy_dir / "admin.sock"
    require(len(os.fsencode(socket_path)) < 108, "socket-path-too-long")
    admin = "unix/" + socket_path.as_posix()
    caddy_file = caddy_dir / "caddy.json"
    package = release / "package"
    runner = package / "scripts/operations/run_component.py"
    caddy = package / "hosting/caddy/caddy.exe"
    require(runner.is_file() and caddy.is_file(), "release-cycle")
    python = paths["runtime"] / "python.exe"
    key = hashlib.sha256(os.path.normcase(str(database.resolve())).encode()).hexdigest()[:20]
    task_specs = {}
    for name in COMPONENTS:
        frontend = name == "frontend"
        argv = (
            ["run", "--config", str(caddy_file)]
            if frontend
            else ["-I", "-S", "-B", str(runner), str(state / "cycle.json"), name]
        )
        task_specs[name] = {
            "name": f"AssessTeams-{key}-{name}",
            "executable": str(caddy if frontend else python),
            "arguments": subprocess.list2cmdline(argv),
            "directory": str(caddy_dir if frontend else paths["runtime"]),
            "account": frontend_account if frontend else services["account"],
        }
    trigger = (now + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for name in DELIVERY:
        task_specs[name].update(boundary=trigger, interval=f"PT{services['delivery_seconds']}S")
    local_now = now.astimezone(ZoneInfo(services["timezone"]))
    task_specs["due"]["boundary"] = f"{local_now.date()}T{services['due_time']}:00"
    return {
        "format": 1,
        "identity": identity,
        "configuration": str(configuration),
        "release": str(release),
        "apiPort": services["api_port"],
        "frontendPort": urlsplit(http["origin"]).port or 443,
        "origin": http["origin"],
        "adminAddress": admin,
        "tasks": task_specs,
    }, frontend_config(document, admin, caddy_dir / "storage")


def read_plan(state):
    plan = json.loads((state / "cycle.json").read_text(encoding="utf-8"))
    require(plan["format"] == 1 and tuple(plan["tasks"]) == COMPONENTS, "cycle-format")
    return plan
