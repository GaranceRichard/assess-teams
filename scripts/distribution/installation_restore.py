"""Internal Python entry for the standalone, Windows-guarded O08 launcher."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from package_common import ROOT, inventory, require
from package_tooling import verified_pip
from restore_selection import (
    anchored,
    check_window,
    isolate,
    no_link,
    read_selection,
    sha_matches,
)


def check_dependencies(release, selection):
    from restore_selection import independent_file

    no_link(str(release / "site-packages"))
    receipt = independent_file(str(release / "installation.json")).read_text(
        encoding="utf-8"
    )
    require(
        json.loads(receipt)
        == {
            "sourceCommit": selection["sourceCommit"],
            "manifestSha256": selection["packageManifestSha256"],
            "runtimeAdmissionSha256": selection["runtimeAdmissionSha256"],
            "dependencies": inventory(release / "site-packages", include_manifest=True),
        },
        "O08_DEPENDENCIES_MISMATCH",
    )


def recheck_runtime(
    selection, decision, decision_sha, admission_path, runtime, expected
):
    shell = (
        Path(os.environ["SystemRoot"])
        / "System32/WindowsPowerShell/v1.0/powershell.exe"
    )
    guard = Path(__file__).with_name("restore-shared-runtime.ps1")
    result = subprocess.run(
        [
            str(shell),
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(guard),
            "-Recheck",
            "-Decision",
            decision,
            "-DecisionSha256",
            decision_sha,
            "-RuntimeAdmission",
            admission_path,
            "-RuntimeAdmissionSha256",
            selection["runtimeAdmissionSha256"],
        ],
        capture_output=True,
        check=False,
    )
    require(result.returncode == 0, "O08_RUNTIME_RECHECK_REFUSED")
    require(
        sorted(
            inventory(runtime, include_manifest=True), key=lambda entry: entry["path"]
        )
        == expected,
        "O08_RUNTIME_CHANGED",
    )
    check_window(selection)


def restore_selected(decision, decision_sha, admission_path, *files):
    selection = read_selection(decision, decision_sha)
    runtime = no_link(selection["runtimeRoot"])
    admission = anchored(admission_path, selection["runtimeAdmissionSha256"])
    require(
        admission["runtimeRoot"] == str(runtime)
        and Path(sys.executable) == runtime / "python.exe",
        "O08_RUNTIME_PATH_MISMATCH",
    )
    expected = sorted(admission["files"], key=lambda entry: entry["path"])
    require(
        sorted(
            inventory(runtime, include_manifest=True), key=lambda entry: entry["path"]
        )
        == expected,
        "O08_RUNTIME_CHANGED",
    )
    # Verify the installed wheels before importing any application dependency.
    clone = selection["clone"]
    raw = anchored(clone["configuration"], clone["configurationSha256"])
    release = no_link(
        str(no_link(raw["paths"]["releases"]) / selection["packageManifestSha256"])
    )
    package = no_link(str(release / "package"))
    sha_matches(ROOT / "manifest.json", selection["toolsManifestSha256"])
    sha_matches(package / "manifest.json", selection["packageManifestSha256"])
    check_dependencies(release, selection)
    sys.path[:0] = [
        str(ROOT / "backend"),
        str(release / "site-packages"),
        str(verified_pip(ROOT)),
    ]
    from tools.sqlite_backup_files import require as backup_require
    from tools.sqlite_restore import restore
    from tools.sqlite_restore_destination import verify_destination

    bundle, configuration, required = isolate(selection, runtime, files, package)
    application = package / "backend"

    def destination(bundle, private, configuration, application, required, confirmed):
        captured = next(
            entry for entry in private["files"] if entry["kind"] == "configuration"
        )
        source = selection["source"]
        backup_require(
            Path(captured["source"]) == Path(source["configuration"])
            and captured["sha256"] == source["configurationSha256"],
            "O08_SOURCE_MISMATCH",
        )
        return verify_destination(
            bundle,
            private,
            configuration,
            application,
            required,
            confirmed,
            shared_runtime=runtime,
        )

    def before_install():
        recheck_runtime(
            selection, decision, decision_sha, admission_path, runtime, expected
        )
        isolate(selection, runtime, files, package)

    return restore(
        bundle,
        selection["point"],
        selection["manifestSha256"],
        configuration,
        application,
        required,
        True,
        reference_backend=application,
        destination_check=destination,
        before_install=before_install,
    ) | {
        "sharedRuntimeAuthorization": {
            "decisionSha256": decision_sha,
            "reference": selection["reference"],
            "admissionSha256": selection["runtimeAdmissionSha256"],
            "windowStartUtc": selection["windowStartUtc"],
            "windowEndUtc": selection["windowEndUtc"],
        }
    }


def main():
    try:
        report = restore_selected(*sys.argv[1:])
    except KeyboardInterrupt:
        print("REFUSED INTERRUPTED", file=sys.stderr)
        return 130
    except Exception as error:  # noqa: BLE001 - Keep paths and input values private.
        code = str(error)
        if not re.fullmatch(r"[A-Z][A-Z0-9_]{2,80}", code):
            code = "O08_INVALID_OR_UNREADABLE_INPUT"
        print(f"REFUSED {code}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
