"""Bind an operator-selected O07 point to a completed O06 transition."""

import json
import re
from pathlib import Path

from cycle_windows import CycleError
from installation_release import reject_link
from package_common import digest

UPGRADE_STAGES = (
    "stop",
    "backup",
    "backup-verification",
    "migration-compatibility",
    "migration",
    "assets",
    "scheduler",
    "startup",
    "completed",
)


def checked_path(path):
    if not path.is_absolute() or path != path.resolve():
        raise CycleError("unsafe-rollback-path")
    for part in (path, *path.parents):
        reject_link(part)
    return path


def previous_transition(state, trace, anchor, active, point, manifest):
    if not re.fullmatch(r"upgrade-[0-9a-f]{32}\.jsonl", trace):
        raise CycleError("upgrade-trace-name")
    path = checked_path(state / trace)
    if not path.is_file():
        raise CycleError("upgrade-trace-missing")
    data = path.read_bytes()
    if digest(data) != anchor:
        raise CycleError("upgrade-trace-anchor")
    records = [json.loads(line) for line in data.splitlines()]
    if tuple(record["stage"] for record in records) != UPGRADE_STAGES:
        raise CycleError("upgrade-trace-incomplete")
    first, last = records[0], records[-1]
    previous = first["from"]
    if (
        first["to"] != active
        or last["to"] != active
        or last["from"] != previous
        or previous.keys() != active.keys()
        or previous["runtimeAdmissionSha256"] != active["runtimeAdmissionSha256"]
        or previous["sourceCommit"] == active["sourceCommit"]
        or previous["manifestSha256"] == active["manifestSha256"]
        or not re.fullmatch(r"[a-f0-9]{40}", previous["sourceCommit"])
        or not re.fullmatch(r"[a-f0-9]{64}", previous["manifestSha256"])
    ):
        raise CycleError("upgrade-transition-mismatch")
    if records[2]["backup"] != {"id": point, "manifestSha256": manifest}:
        raise CycleError("upgrade-point-mismatch")
    return previous


def ensure_isolated(state, source_config, source, clone_state, clone_config, clone):
    from installation_plan import overlaps

    def private_paths(control, config, document):
        return (
            control,
            config,
            *document["paths"].values(),
            *document["secrets"].values(),
            document["http"]["certificate_file"],
            document["http"]["private_key_file"],
        )

    runtime = source["paths"]["runtime"]
    if runtime != clone["paths"]["runtime"]:
        raise CycleError("shared-private-runtime-required")
    source_paths = private_paths(state, source_config, source)
    clone_paths = private_paths(clone_state, clone_config, clone)
    for path in clone_paths:
        checked_path(Path(path))
    if any(
        overlaps(old, new)
        for old in source_paths
        for new in clone_paths
        if not old == new == runtime
    ):
        raise CycleError("clone-not-isolated")
    if any(overlaps(clone_state, path) for path in clone_paths[1:]):
        raise CycleError("clone-control-overlap")
