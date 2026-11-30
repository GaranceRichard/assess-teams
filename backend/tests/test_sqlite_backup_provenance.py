"""NC02: origins can disappear or change while captured provenance stays verifiable."""

import os
import subprocess

import pytest

from tests import sqlite_backup_helpers
from tests.installation_helpers import private_file
from tests.sqlite_backup_helpers import capture, reseal, rewrite, verify
from tools.sqlite_backup_bundle import verify_bundle
from tools.sqlite_backup_files import BackupError, digest

backup_instance = sqlite_backup_helpers.backup_instance
pytestmark = [pytest.mark.functional, pytest.mark.integration]


def prepare_origin(config):
    origin = private_file(config, "fixture-origin")
    origin.mkdir()
    (origin / "fixture.crt").write_text("synthetic certificate", encoding="utf-8")
    (origin / "fixture.key").write_text("synthetic TLS key", encoding="utf-8")
    rewrite(
        config,
        lambda document: document["http"].update(
            certificate_file=os.path.relpath(origin / "fixture.crt", config.parent),
            private_key_file=str(origin / "fixture.key"),
        ),
    )
    return origin


def redirect(origin, target):
    if os.name == "nt":
        subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "New-Item -ItemType Junction -Path $env:MEP064_TEST_JUNCTION "
                "-Target $env:MEP064_TEST_JUNCTION_TARGET -ErrorAction Stop | Out-Null",
            ],
            env={
                **os.environ,
                "MEP064_TEST_JUNCTION": str(origin),
                "MEP064_TEST_JUNCTION_TARGET": str(target),
            },
            check=True,
            capture_output=True,
        )
        assert origin.is_junction()
    else:
        origin.symlink_to(target, target_is_directory=True)


def remove_redirect(origin):
    if origin.is_junction():
        origin.rmdir()
    else:
        origin.unlink()


@pytest.mark.parametrize("legacy", [False, True])
def test_verify_is_independent_of_replaced_original_directory(backup_instance, legacy):
    origin = prepare_origin(backup_instance[0])
    bundle = capture(backup_instance)
    if legacy:

        def use_legacy_inventory(private):
            private.pop("format", None)
            private.pop("references", None)

        rewrite(bundle / "private-inventory.json", use_legacy_inventory)
        reseal(bundle)
    anchor = digest(bundle / "manifest.json")
    moved = origin.rename(origin.with_name("moved"))
    verify_bundle(bundle, anchor, confirmed=True)

    redirect(origin, moved)
    try:
        assert verify_bundle(bundle, anchor, confirmed=True)["backup_id"] == bundle.name
        assert digest(bundle / "manifest.json") == anchor
    finally:
        remove_redirect(origin)


def test_current_inventory_preserves_alias_resolved_at_capture(backup_instance):
    config, _, _ = backup_instance
    origin = prepare_origin(config)
    alias = origin.with_name("alias")
    redirect(alias, origin)
    try:
        declared = os.path.relpath(alias / "fixture.crt", config.parent)
        rewrite(config, lambda document: document["http"].update(certificate_file=declared))
        bundle = capture(backup_instance)
    finally:
        remove_redirect(alias)

    anchor = digest(bundle / "manifest.json")
    assert verify_bundle(bundle, anchor, confirmed=True)["backup_id"] == bundle.name

    def alter_reference(private):
        private["references"]["http.certificate_file"]["declared"] = "different/fixture.crt"

    rewrite(bundle / "private-inventory.json", alter_reference)
    reseal(bundle)
    with pytest.raises(BackupError, match="^PROVENANCE_MISMATCH$"):
        verify(bundle)


def test_verify_refuses_redirect_inside_bundle(backup_instance, tmp_path):
    bundle = capture(backup_instance)
    link = bundle / "unexpected"
    outside = tmp_path / "outside-bundle"
    outside.mkdir()
    redirect(link, outside)
    try:
        with pytest.raises(BackupError, match="^UNSAFE_PATH$"):
            verify(bundle)
    finally:
        remove_redirect(link)
