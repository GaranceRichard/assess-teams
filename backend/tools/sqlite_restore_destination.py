"""Validate the isolated O08 destination against the selected closed inventory."""

import os
from pathlib import Path

from config.installation import load_installation, read_document
from config.installation_paths import overlaps, validate_local_database
from tools.sqlite_backup_files import (
    application_files,
    digest,
    private_root,
    regular,
    require,
    tree_files,
)
from tools.sqlite_backup_provenance import legacy_normalizer

CODE_KINDS = ("application", "frontend", "static", "runtime")
SQLITE_SUFFIXES = ("", "-wal", "-shm", "-journal")


def check_application(application, paths, records):
    expected = {
        record["restore_path"]: (record["size"], record["sha256"])
        for record in records
        if record["kind"] in CODE_KINDS
    }
    observed = {}
    for kind in CODE_KINDS:
        root = application if kind == "application" else paths[kind]
        files = application_files(root) if kind == "application" else tree_files(root)
        for path in files:
            regular(path)
            name = f"{kind}/{path.relative_to(root).as_posix()}"
            observed[name] = (path.stat().st_size, digest(path))
    require(observed == expected, "APPLICATION_VERSION_MISMATCH")


def protect_source(bundle, private, records, destinations, shared_runtime):
    captured = next(record for record in records if record["kind"] == "configuration")
    original = read_document(bundle / captured["path"])
    normalize = legacy_normalizer(captured["source"])
    original_runtime = Path(normalize(original["paths"]["runtime"]))
    original_paths = [private["source"], *(r["source"] for r in records)]
    original_paths.extend(original["paths"].values())
    protected = [Path(normalize(raw)) for raw in original_paths]
    if shared_runtime is not None:
        other_source = [private["source"]]
        other_source.extend(r["source"] for r in records if r["kind"] != "runtime")
        other_source.extend(value for key, value in original["paths"].items() if key != "runtime")
        require(
            shared_runtime == original_runtime
            and not overlaps(shared_runtime, bundle.parent)
            and not any(overlaps(shared_runtime, p) for p in destinations)
            and not any(overlaps(shared_runtime, Path(normalize(p))) for p in other_source),
            "DESTINATION_NOT_ISOLATED",
        )
    for destination in destinations:
        require(
            not overlaps(destination, bundle.parent)
            and not any(path.is_absolute() and overlaps(destination, path) for path in protected),
            "DESTINATION_NOT_ISOLATED",
        )


def check_required(paths, records):
    expected = [record for record in records if record["kind"] == "required"]
    require(len(paths) == len(expected), "REQUIRED_FILES_MISMATCH")
    require(len(set(paths)) == len(paths), "REQUIRED_FILES_MISMATCH")
    for path, record in zip(paths, expected, strict=True):
        regular(path)
        require(
            path.stat().st_size == record["size"] and digest(path) == record["sha256"],
            "REQUIRED_FILES_MISMATCH",
        )


def require_empty(database):
    for suffix in SQLITE_SUFFIXES:
        candidate = database.with_name(database.name + suffix)
        require(not os.path.lexists(candidate), "DESTINATION_EXISTS")


def verify_destination(
    bundle,
    private,
    configuration,
    application,
    required_files,
    confirmed,
    *,
    required_records=None,
    shared_runtime=None,
):
    require(
        all(path.is_absolute() for path in (configuration, application, *required_files)),
        "ABSOLUTE_PATHS_REQUIRED",
    )
    require(
        all(path == path.resolve() for path in (configuration, application, *required_files)),
        "UNSAFE_PATH",
    )
    regular(configuration)
    configuration_sha = digest(configuration)
    settings = load_installation({"ASSESS_CONFIG_FILE": str(configuration)})
    document = settings["INSTALLATION"]
    paths = document["paths"]
    if shared_runtime is not None:
        require(shared_runtime == paths["runtime"], "DESTINATION_NOT_ISOLATED")
        # Only the runtime directory itself may take the read-only exception.
        require(shared_runtime not in required_files, "REQUIRED_FILES_MISMATCH")
    database = document["sqlite"]["file"]
    require(paths["releases"] in application.parents, "APPLICATION_OUTSIDE_RELEASES")
    # The installation loader resolves paths. Also check the declared data path before
    # resolution so a symlink or junction cannot redirect the exclusive write.
    raw = read_document(configuration)
    declared = Path(os.path.abspath(configuration.parent / raw["sqlite"]["file"]))
    require(declared == database, "UNSAFE_PATH")
    validate_local_database(database)
    private_root(database.parent, confirmed)
    require(
        not any(p.is_symlink() or p.is_junction() for p in database.parent.parents),
        "UNSAFE_PATH",
    )
    require_empty(database)
    records = private["files"]
    private_files = (
        *document["secrets"].values(),
        document["http"]["certificate_file"],
        document["http"]["private_key_file"],
    )
    for path in private_files:
        regular(path)
    # The release root below already protects every installed file beneath it.
    # Each required file still receives its own type and digest check.
    external = [path for path in required_files if not path.is_relative_to(paths["releases"])]
    directories = [
        value for key, value in paths.items() if key != "runtime" or shared_runtime is None
    ]
    protect_source(
        bundle,
        private,
        records,
        [configuration, database, application, *directories, *private_files, *external],
        shared_runtime,
    )
    require(all(not overlaps(database, path) for path in required_files), "UNSAFE_PATH")
    check_required(required_files, records if required_records is None else required_records)
    check_application(application, paths, records)
    require(digest(configuration) == configuration_sha, "CONFIGURATION_CHANGED")
    return database, configuration_sha
