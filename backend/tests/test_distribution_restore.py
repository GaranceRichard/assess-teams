"""Standalone O08 uses the verified O07 point and the exact shared runtime."""

import json
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from uuid import uuid4

import pytest

from tests import sqlite_backup_helpers, test_sqlite_restore
from tests.distribution_database_helpers import DISTRIBUTION
from tests.sqlite_backup_helpers import rewrite, verify
from tools.sqlite_backup_files import BackupError, digest
from tools.sqlite_restore import restore
from tools.sqlite_restore_destination import verify_destination

backup_instance = sqlite_backup_helpers.backup_instance
recovery = test_sqlite_restore.recovery
pytestmark = [pytest.mark.functional, pytest.mark.integration]


@pytest.fixture
def shared_recovery(recovery, backup_instance):
    bundle, target, options = recovery
    runtime = Path(json.loads(backup_instance[0].read_text("utf-8"))["paths"]["runtime"])
    rewrite(options["--configuration"], lambda doc: doc["paths"].update(runtime=str(runtime)))
    # This opt-in exists only behind the standalone verifier or MEP-065.
    arguments = (
        bundle,
        bundle.name,
        options["--expected-manifest-sha256"],
        options["--configuration"],
        options["--application"],
        [options["--required-file"]],
        True,
    )
    return arguments, target, runtime, options


def witnesses(root):
    return {path: digest(path) for path in root.rglob("*") if path.is_file()}


def test_legacy_requires_disjoint_runtime_and_shared_point_recovers(
    shared_recovery, backup_instance, tmp_path, capsys
):
    arguments, target, runtime, options = shared_recovery
    bundle = arguments[0]
    source_sha = digest(backup_instance[1])
    original = witnesses(bundle)
    assert test_sqlite_restore.run(options) == 1  # The unapproved share stays refused.
    assert capsys.readouterr().err == "REFUSED DESTINATION_NOT_ISOLATED\n"
    assert not list(target.parent.iterdir())
    moved = tmp_path / "transfer" / bundle.name
    from shutil import copytree

    moved.parent.mkdir(mode=0o700)
    assert verify(bundle) == verify(copytree(bundle, moved))
    destination_check = partial(verify_destination, shared_runtime=runtime)
    report = restore(moved, *arguments[1:], destination_check=destination_check)
    assert report["status"] == "restored"
    assert report["database_sha256"] == digest(target)
    assert verify(moved) == verify(bundle)
    assert digest(backup_instance[1]) == source_sha
    assert witnesses(bundle) == original


@pytest.mark.parametrize("case", ["contents", "required", "overlap", "late-acl", "interruption"])
def test_shared_refusals_preserve_point_and_allow_clean_retry(
    shared_recovery, backup_instance, case
):
    arguments, target, runtime, options = shared_recovery
    original_arguments = arguments
    configuration = options["--configuration"]
    original = configuration.read_bytes()
    bundle_before = witnesses(arguments[0])
    source_sha = digest(backup_instance[1])
    runtime_file = runtime / "index.html"
    runtime_bytes = runtime_file.read_bytes()
    expected = "DESTINATION_NOT_ISOLATED"
    error_type = BackupError
    recheck = None
    if case == "contents":
        runtime_file.write_text("substituted runtime witness", "utf-8")
        expected = "APPLICATION_VERSION_MISMATCH"
    elif case == "required":
        arguments = (*arguments[:5], [runtime_file], True)
    elif case == "overlap":
        rewrite(configuration, lambda doc: doc["paths"].update(backups=str(arguments[0].parent)))
    elif case == "late-acl":

        def recheck():
            assert len(list(target.parent.glob(".restore-*"))) == 1
            raise BackupError("O08_RUNTIME_RECHECK_REFUSED")

        expected = "O08_RUNTIME_RECHECK_REFUSED"
    else:

        def recheck():
            raise KeyboardInterrupt

        error_type = KeyboardInterrupt
        expected = None
    destination_check = partial(verify_destination, shared_runtime=runtime)
    with pytest.raises(error_type, match=expected):
        restore(*arguments, destination_check=destination_check, before_install=recheck)
    assert not list(target.parent.iterdir())
    assert witnesses(arguments[0]) == bundle_before
    assert digest(backup_instance[1]) == source_sha
    configuration.write_bytes(original)
    runtime_file.write_bytes(runtime_bytes)
    assert restore(*original_arguments, destination_check=destination_check)["status"] == "restored"
    with pytest.raises(BackupError, match="DESTINATION_EXISTS"):
        restore(*original_arguments, destination_check=destination_check)


def test_anchored_selection_refuses_changed_point_anchor_and_relative_alias(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(DISTRIBUTION))
    from restore_selection import no_link, read_selection

    anchor = tmp_path / "decision.json"
    now = datetime.now(UTC)
    selection = {
        "format": 1,
        "decision": "o08-shared-runtime",
        "reference": "fictitious",
        "source": dict.fromkeys(("configuration", "configurationSha256", "control"), "source"),
        "clone": dict.fromkeys(("configuration", "configurationSha256", "control"), "clone"),
        "bundle": str(tmp_path / "bundle"),
        "point": str(uuid4()),
        "manifestSha256": "a" * 64,
        "runtimeRoot": str(tmp_path / "runtime"),
        "runtimeAdmissionSha256": "b" * 64,
        "sourceCommit": "c" * 40,
        "packageManifestSha256": "d" * 64,
        "toolsSourceCommit": "e" * 40,
        "toolsManifestSha256": "f" * 64,
        "windowStartUtc": (now - timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "windowEndUtc": (now + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    anchor.write_text(json.dumps(selection), "utf-8")
    trusted_sha = digest(anchor)
    assert read_selection(str(anchor), trusted_sha) == selection
    rewrite(anchor, lambda doc: doc.update(point=str(uuid4())))
    with pytest.raises(ValueError, match="O08_ANCHOR_MISMATCH"):
        read_selection(str(anchor), trusted_sha)
    with pytest.raises(ValueError, match="O08_ANCHOR_REQUIRED"):
        read_selection(str(anchor), "")
    with pytest.raises(ValueError, match="O08_UNSAFE_PATH"):
        no_link("runtime")
    with pytest.raises(ValueError, match="O08_UNSAFE_PATH"):
        no_link(str(tmp_path / ".." / tmp_path.name / "runtime"))
