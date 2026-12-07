"""Transaction de pose locale d'un package verifie et de ses wheels."""

import json
import shutil
import stat
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from installation_plan import overlaps, verify_package
from package_common import inventory, read_json, require, write_json
from python_wheelhouse import install_verified_wheels
from python_wheelhouse import verify as verify_wheels


def reject_link(path):
    try:
        metadata = path.lstat()
    except FileNotFoundError:
        return
    require(
        not stat.S_ISLNK(metadata.st_mode)
        and not getattr(metadata, "st_file_attributes", 0)
        & stat.FILE_ATTRIBUTE_REPARSE_POINT,
        "MEP-061: destination liee refusee",
    )


def check_release(release, identity):
    reject_link(release)
    verify_package(
        release / "package", identity["manifestSha256"], identity["sourceCommit"]
    )
    receipt = read_json(release / "installation.json")
    require(
        receipt
        == {
            **identity,
            "dependencies": inventory(release / "site-packages", include_manifest=True),
        },
        "MEP-061: identite ou dependances de la version installee divergentes",
    )


def pending_assets(source, destination):
    reject_link(destination)
    expected_names = {path.name for path in source.iterdir()}
    if not destination.exists():
        return sorted(expected_names)
    require(destination.is_dir(), "MEP-061: destination assets invalide")
    actual_names = {path.name for path in destination.iterdir()}
    expected_files = [
        entry
        for entry in inventory(source, include_manifest=True)
        if entry["path"].split("/", 1)[0] in actual_names
    ]
    require(
        actual_names <= expected_names
        and inventory(destination, include_manifest=True) == expected_files,
        "MEP-061: assets existants divergents",
    )
    return sorted(expected_names - actual_names)


def publish_assets(source, destination):
    if not pending_assets(source, destination):
        return
    with tempfile.TemporaryDirectory(
        dir=destination.parent, prefix=".assess-assets-"
    ) as staging:
        staged = Path(staging) / "assets"
        shutil.copytree(source, staged, symlinks=True)
        require(not pending_assets(source, staged), "MEP-061: copie assets incomplete")
        destination.mkdir(exist_ok=True)
        for name in pending_assets(source, destination):
            (staged / name).rename(destination / name)
        require(
            not pending_assets(source, destination), "MEP-061: pose assets incomplete"
        )


def publish_release(package, release, python, identity, event, *, quiet=False):
    with tempfile.TemporaryDirectory(
        dir=release.parent, prefix=".assess-install-"
    ) as staging:
        staged = Path(staging) / "release"
        payload = staged / "package"
        shutil.copytree(package, payload, symlinks=True)
        verify_package(payload, identity["manifestSha256"], identity["sourceCommit"])
        event("package-copied")
        wheelhouse = payload / "python"
        dependencies = staged / "site-packages"
        wheel_options = {"quiet": True} if quiet else {}
        locked = verify_wheels(wheelhouse, **wheel_options)
        event("wheels-verified")
        install_verified_wheels(wheelhouse, python, dependencies, locked, **wheel_options)
        event("wheels-installed")
        write_json(
            staged / "installation.json",
            {
                **identity,
                "dependencies": inventory(dependencies, include_manifest=True),
            },
        )
        staged.rename(release)


def ensure_release(package, release, python, identity, event, *, quiet=False):
    reject_link(release)
    if release.exists():
        for name in ("package", "installation.json", "site-packages"):
            reject_link(release / name)
        check_release(release, identity)
        event("release-reused")
    else:
        publish_release(package, release, python, identity, event, quiet=quiet)
        event("release-published")


def install_release(package, document, python, identity):
    """Pose apres precontrole du runtime, ou essai technique sur un banc jetable."""
    paths = document["paths"]
    release = paths["releases"] / identity["manifestSha256"]
    destinations = {
        "frontend": paths["frontend"],
        "static/swagger-ui": paths["static"] / "swagger-ui",
    }
    require(
        not any(overlaps(release, paths[name]) for name in ("frontend", "static")),
        "MEP-061: collision avec le repertoire de version",
    )
    reject_link(release)
    for name, destination in destinations.items():
        pending_assets(package / "web" / name, destination)
    journal = paths["logs"] / f"mep-061-{uuid4().hex}.jsonl"
    with journal.open("x", encoding="utf-8") as stream:

        def event(step, **details):
            record = {
                "at": datetime.now(UTC).isoformat(),
                "step": step,
                **identity,
                **details,
            }
            stream.write(json.dumps(record) + "\n")
            stream.flush()

        event("started")
        try:
            ensure_release(package, release, python, identity, event)
            for name, destination in destinations.items():
                publish_assets(release / "package/web" / name, destination)
                event("assets-verified", component=name)
        except (OSError, ValueError, subprocess.SubprocessError, KeyboardInterrupt):
            event("failed")
            raise
        event("completed")
    return release, journal
