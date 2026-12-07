"""Verify a pinned forward transition and prepare its inactive MEP-061 release."""

import json
import os
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from cycle_plan import make_plan
from cycle_windows import CycleError
from installation_cycle import digest
from installation_plan import overlaps, verify_package
from installation_release import ensure_release, reject_link
from package_common import read_json, require


def identity_for(args, previous):
    identity = {
        "sourceCommit": args.source,
        "manifestSha256": args.manifest_sha256,
        "runtimeAdmissionSha256": previous["runtimeAdmissionSha256"],
    }
    require(re.fullmatch(r"[0-9a-f]{40}", args.source), "source")
    for manifest in (args.from_manifest_sha256, args.manifest_sha256):
        require(re.fullmatch(r"[0-9a-f]{64}", manifest), "manifest")
    require(previous["manifestSha256"] == args.from_manifest_sha256, "origin")
    require(
        previous["sourceCommit"] != args.source
        and args.from_manifest_sha256 != args.manifest_sha256,
        "same-release",
    )
    return identity


def version(package):
    value = read_json(package / "manifest.json")["version"]
    require(re.fullmatch(r"(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}", value), "version")
    return tuple(map(int, value.split(".")))


def check_migration_files(previous, candidate):
    for old_file in previous.glob("*/migrations/*.py"):
        new_file = candidate / old_file.relative_to(previous)
        require(
            new_file.is_file() and new_file.read_bytes() == old_file.read_bytes(),
            "migration-history",
        )


def stage_release(args, document, previous, identity, event):
    package = args.package.absolute()
    reject_link(package)
    package = package.resolve(strict=True)
    paths = document["paths"]
    release = paths["releases"] / identity["manifestSha256"]
    require(
        not any(overlaps(package, root) for root in (*paths.values(), args.state))
        and not any(overlaps(release, paths[key]) for key in ("frontend", "static")),
        "package-overlap",
    )
    verify_package(
        package,
        identity["manifestSha256"],
        identity["sourceCommit"],
        runtime=paths["runtime"],
        admission=(args.runtime_admission, identity["runtimeAdmissionSha256"]),
    )
    previous_package = previous / "package"
    require(version(package) >= version(previous_package), "version-regression")
    check_migration_files(previous_package / "backend", package / "backend")
    for name in ("scripts/operations/run_component.py", "hosting/caddy/caddy.exe"):
        require((package / name).is_file(), "cycle-entrypoint")
    ensure_release(package, release, paths["runtime"] / "python.exe", identity, event, quiet=True)
    return release


def verify_control(state, plan):
    configuration = Path(plan["configuration"])
    caddy = state / "frontend/caddy.json"
    for path in (state / "cycle.json", caddy.parent, caddy, configuration):
        reject_link(path)
    if (
        digest(configuration) != plan["configurationSha256"]
        or digest(caddy) != plan["frontendSha256"]
    ):
        raise CycleError("configuration-changed")
    return configuration


def next_cycle(document, configuration, release, identity, state, previous):
    plan, caddy = make_plan(
        document,
        configuration,
        release,
        identity,
        state,
        previous["tasks"]["frontend"]["account"],
        datetime.now(UTC),
    )
    current_caddy = json.loads((state / "frontend/caddy.json").read_text(encoding="utf-8"))
    if json.dumps(current_caddy, sort_keys=True) != json.dumps(caddy, sort_keys=True):
        raise CycleError("frontend-configuration-changed")
    for name, task in plan["tasks"].items():
        old = previous["tasks"][name]
        for key in ("name", "account", "directory", "interval"):
            if task.get(key) != old.get(key):
                raise CycleError("task-configuration-changed")
        if "boundary" in old:
            task["boundary"] = old["boundary"]
    for key in ("configurationSha256", "frontendSha256"):
        plan[key] = previous[key]
    return plan


def run_installed(release, python, configuration, script, *arguments, input_text=None):
    environment = dict(
        os.environ,
        ASSESS_CONFIG_FILE=str(configuration),
        DJANGO_SETTINGS_MODULE="config.settings_production",
    )
    if os.name == "nt":
        system = Path(os.environ["SystemRoot"]) / "System32"
        environment["PATH"] = os.pathsep.join((str(python.parent), str(system)))
    entry = "import sys; sys.path[:0] = sys.argv[1:3]; del sys.argv[1:3]\n" + script
    result = subprocess.run(
        [
            str(python),
            "-I",
            "-S",
            "-B",
            "-c",
            entry,
            str(release / "package/backend"),
            str(release / "site-packages"),
            *map(str, arguments),
        ],
        cwd=python.parent,
        env=environment,
        stdin=subprocess.DEVNULL if input_text is None else None,
        input=input_text.encode("utf-8") if input_text is not None else None,
        capture_output=True,
        check=False,
    )
    require(result.returncode == 0, "isolated-operation")
    return result.stdout.decode("utf-8")
