"""O08 operator CLI for restoring a verified point into a fresh isolated SQLite file."""

import hashlib
import json
import os
import platform
import shutil
import sqlite3
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

import django
from django.core.exceptions import ImproperlyConfigured

from tools.sqlite_backup import PrivateArgumentParser
from tools.sqlite_backup_bundle import verify_bundle
from tools.sqlite_backup_checks import inspect_database
from tools.sqlite_backup_files import BackupError, digest, regular, require
from tools.sqlite_backup_schema import trusted_reference
from tools.sqlite_restore_destination import require_empty, verify_destination


def check_release_schema(objects, reference_backend=None):
    # MEP-064 permits independent tables. The MEP-025 migration check for the
    # installed application requires the exact application tables and no triggers.
    reference = (
        trusted_reference() if reference_backend is None else trusted_reference(reference_backend)
    )
    expected = {name for kind, name, *_ in reference["schema"] if kind == "table"}
    actual = {name for kind, name, *_ in objects if kind in {"table", "view"}}
    require(
        {name for name in actual if not name.startswith("sqlite_")}
        == {name for name in expected if not name.startswith("sqlite_")}
        and not any(kind == "trigger" for kind, *_ in objects),
        "RELEASE_SCHEMA_MISMATCH",
    )


def restore(
    bundle,
    point,
    manifest_sha,
    configuration,
    application,
    required_files,
    confirmed,
    *,
    reference_backend=None,
    destination_check=verify_destination,
    before_install=None,
):
    started = time.monotonic()
    started_utc = datetime.now(UTC).isoformat()
    require(confirmed, "ISOLATED_PRIVATE_DESTINATION_REQUIRED")
    bundle = bundle.absolute()
    require(bundle.name == point, "RESTORE_POINT_MISMATCH")
    manifest = bundle / "manifest.json"
    regular(manifest)
    manifest_bytes = manifest.read_bytes()
    require(hashlib.sha256(manifest_bytes).hexdigest() == manifest_sha, "MANIFEST_ALTERED")
    public = verify_bundle(
        bundle, manifest_sha, confirmed=confirmed, reference_backend=reference_backend
    )
    require(public == json.loads(manifest_bytes.decode("utf-8")), "MANIFEST_ALTERED")
    require(public["backup_id"] == point, "RESTORE_POINT_MISMATCH")
    inventory = bundle / "private-inventory.json"
    regular(inventory)
    inventory_bytes = inventory.read_bytes()
    # Parse only the same private inventory verified by MEP-064.
    require(
        hashlib.sha256(inventory_bytes).hexdigest() == public["inventory_sha256"],
        "INVENTORY_ALTERED",
    )
    private = json.loads(inventory_bytes.decode("utf-8"))
    require(
        private["runtime"]
        == {
            "python": platform.python_version(),
            "django": django.get_version(),
            "sqlite": sqlite3.sqlite_version,
        },
        "RUNTIME_VERSION_MISMATCH",
    )
    verified = time.monotonic()
    database, configuration_sha = destination_check(
        bundle, private, configuration, application, required_files, confirmed
    )
    prepared = time.monotonic()
    saved = bundle / "database.sqlite3"
    regular(saved)
    staged = database.parent / f".restore-{uuid.uuid4().hex}"
    target = staged.open("xb")
    try:
        with target, saved.open("rb") as source:
            shutil.copyfileobj(source, target)
            target.flush()
            os.fsync(target.fileno())
        copied = time.monotonic()
        require(digest(staged) == public["database_sha256"], "DATABASE_ALTERED")
        observed = inspect_database(staged, database.parent)
        for key in ("schema_sha256", "migrations_sha256"):
            require(observed[key] == public[key], "SCHEMA_MISMATCH")
        check_release_schema(observed["objects"], reference_backend)
        require(digest(configuration) == configuration_sha, "CONFIGURATION_CHANGED")
        if before_install is not None:
            before_install()
        require_empty(database)
        # On NTFS and supported local test filesystems, linking is atomic and
        # fails if another process created the destination after our last check.
        try:
            os.link(staged, database)
        except FileExistsError:
            raise BackupError("DESTINATION_EXISTS") from None
        except OSError:
            raise BackupError("DESTINATION_INSTALL_REFUSED") from None
    finally:
        staged.unlink()
    finished = time.monotonic()
    return {
        "status": "restored",
        "backup_id": point,
        "manifest_sha256": manifest_sha,
        "application_sha256": public["application_sha256"],
        "schema_sha256": public["schema_sha256"],
        "migrations_sha256": public["migrations_sha256"],
        "database_sha256": public["database_sha256"],
        "capture_started_utc": public["started_utc"],
        "capture_finished_utc": public["finished_utc"],
        "restore_started_utc": started_utc,
        "restore_finished_utc": datetime.now(UTC).isoformat(),
        "restore_milliseconds": round((finished - started) * 1000),
        "phases_milliseconds": {
            "bundle_verification": round((verified - started) * 1000),
            "destination_verification": round((prepared - verified) * 1000),
            "copy": round((copied - prepared) * 1000),
            "copy_verification_and_install": round((finished - copied) * 1000),
        },
    }


def main(argv=None):
    parser = PrivateArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--point", required=True)
    parser.add_argument("--expected-manifest-sha256", required=True)
    parser.add_argument("--configuration", type=Path, required=True)
    parser.add_argument("--application", type=Path, required=True)
    parser.add_argument("--required-file", type=Path, action="append", default=[])
    parser.add_argument("--isolated-private-destination-confirmed", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = restore(
            args.bundle,
            args.point,
            args.expected_manifest_sha256,
            args.configuration,
            args.application,
            args.required_file,
            args.isolated_private_destination_confirmed,
        )
    except KeyboardInterrupt:
        print("REFUSED INTERRUPTED", file=sys.stderr)
        return 130
    except BackupError as error:
        print(f"REFUSED {error}", file=sys.stderr)
        return 1
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        RecursionError,
        sqlite3.Error,
        ImproperlyConfigured,
    ):
        print("REFUSED INVALID_OR_UNREADABLE_INPUT", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
