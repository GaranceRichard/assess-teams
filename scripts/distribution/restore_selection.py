"""Read the anchored standalone O08 decision and prove path isolation."""

import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from package_common import require

INSTANCE_FIELDS = {"configuration", "configurationSha256", "control"}
FIELDS = {
    "format",
    "decision",
    "reference",
    "source",
    "clone",
    "bundle",
    "point",
    "manifestSha256",
    "runtimeRoot",
    "runtimeAdmissionSha256",
    "sourceCommit",
    "packageManifestSha256",
    "toolsSourceCommit",
    "toolsManifestSha256",
    "windowStartUtc",
    "windowEndUtc",
}


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "O08_DUPLICATE_FIELD")
    return result


def no_link(value):
    path = Path(value)
    require(
        path.is_absolute() and str(path) == value and path == path.resolve(),
        "O08_UNSAFE_PATH",
    )
    # On Windows resolve also expands short names, substituted drives and junctions.
    for part in (path, *path.parents):
        if not part.exists() and not part.is_symlink() and not part.is_junction():
            continue
        attributes = getattr(part.lstat(), "st_file_attributes", 0)
        require(not part.is_symlink() and not (attributes & 0x400), "O08_UNSAFE_PATH")
    return path


def independent_file(value):
    path = no_link(value)
    require(path.is_file() and path.stat().st_nlink == 1, "O08_UNSAFE_PATH")
    return path


def sha_matches(path, anchor):
    require(re.fullmatch(r"[0-9a-f]{64}", anchor), "O08_ANCHOR_REQUIRED")
    with path.open("rb") as stream:
        require(
            hashlib.file_digest(stream, "sha256").hexdigest() == anchor,
            "O08_ANCHOR_MISMATCH",
        )


def anchored(path, anchor):
    require(re.fullmatch(r"[0-9a-f]{64}", anchor), "O08_ANCHOR_REQUIRED")
    content = independent_file(path).read_bytes()
    require(hashlib.sha256(content).hexdigest() == anchor, "O08_ANCHOR_MISMATCH")
    return json.loads(content.decode("utf-8"), object_pairs_hook=unique_object)


def check_window(selection):
    def utc(key):
        return datetime.strptime(selection[key], "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=UTC
        )

    require(
        utc("windowStartUtc") <= datetime.now(UTC) < utc("windowEndUtc"),
        "O08_MAINTENANCE_WINDOW",
    )


def read_selection(path, anchor):
    selection = anchored(path, anchor)
    require(
        selection.keys() == FIELDS
        and type(selection["format"]) is int
        and selection["format"] == 1
        and selection["decision"] == "o08-shared-runtime"
        and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", selection["reference"])
        and all(selection[k].keys() == INSTANCE_FIELDS for k in ("source", "clone"))
        and str(UUID(selection["point"])) == selection["point"]
        and all(
            re.fullmatch(r"[0-9a-f]{40}", selection[k])
            for k in ("sourceCommit", "toolsSourceCommit")
        )
        and all(
            re.fullmatch(r"[0-9a-f]{64}", selection[k])
            for k in (
                "manifestSha256",
                "packageManifestSha256",
                "runtimeAdmissionSha256",
                "toolsManifestSha256",
            )
        ),
        "O08_DECISION_REFUSED",
    )
    check_window(selection)
    return selection


def instance_paths(instance, runtime):
    from config.installation import load_installation_document, read_document
    from tools.sqlite_backup_provenance import configuration_references

    path = independent_file(instance["configuration"])
    sha_matches(path, instance["configurationSha256"])
    control = no_link(instance["control"])
    require(control.is_dir(), "O08_CONTROL_REQUIRED")
    raw = read_document(path)
    require(raw["paths"]["runtime"] == str(runtime), "O08_RUNTIME_PATH_MISMATCH")
    mutable = [path, control]
    mutable.extend(
        no_link(value) for key, value in raw["paths"].items() if key != "runtime"
    )
    for key, value in configuration_references(raw).items():
        if key == "sqlite.file":
            database = no_link(value)
            for suffix in ("", "-wal", "-shm", "-journal"):
                sidecar = no_link(str(database) + suffix)
                if sidecar.exists():
                    independent_file(str(sidecar))
            mutable.append(database)
        else:
            mutable.append(independent_file(value))
    _, document = load_installation_document({"ASSESS_CONFIG_FILE": str(path)})
    return path, control, document, mutable


def isolate(selection, runtime, required, package):
    from config.installation_paths import overlaps
    from cycle_windows import CycleError
    from rollback_history import ensure_isolated

    source_config, source_control, source, old = instance_paths(
        selection["source"], runtime
    )
    clone_config, clone_control, clone, new = instance_paths(
        selection["clone"], runtime
    )
    require(
        package
        == clone["paths"]["releases"] / selection["packageManifestSha256"] / "package",
        "O08_CLONE_PACKAGE_MISMATCH",
    )
    bundle = no_link(selection["bundle"])
    require(bundle.name == selection["point"], "RESTORE_POINT_MISMATCH")
    required = [independent_file(path) for path in required]
    require(
        not any(
            overlaps(runtime, path) for path in (*old, *new, *required, bundle.parent)
        )
        and not any(overlaps(bundle.parent, path) for path in (*new, *required))
        and not any(overlaps(clone_control, path) for path in required)
        and not any(overlaps(src, dst) for src in old for dst in required),
        "DESTINATION_NOT_ISOLATED",
    )
    try:
        ensure_isolated(
            source_control, source_config, source, clone_control, clone_config, clone
        )
    except CycleError:
        raise ValueError("DESTINATION_NOT_ISOLATED") from None
    return bundle, clone_config, required
