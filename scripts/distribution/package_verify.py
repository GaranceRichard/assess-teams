"""Verify package provenance and invoke the target preflight when requested."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from package_caddy import verify as verify_caddy
from package_common import (
    BLOCKERS,
    LEGACY_BLOCKERS,
    ROOT,
    RUNTIME_REQUIREMENT,
    digest,
    inventory,
    read_json,
    require,
    safe_path,
    scan,
)
from package_components import component_inventory
from package_inputs import frontend_contract, wheels_contract
from package_sources import commands, git, source_records


def verify(
    directory,
    expected_sha256,
    source_sha,
    integrity_only=False,
    *,
    runtime=None,
    runtime_admission=None,
    runtime_admission_sha256=None,
):
    directory = Path(directory).resolve()
    manifest_path = directory / "manifest.json"
    require(
        digest(manifest_path.read_bytes()) == expected_sha256,
        "External manifest SHA-256 mismatch",
    )
    manifest = read_json(manifest_path)
    require(
        manifest["format"] in (1, 2) and manifest["product"] == "assess-teams",
        "Unknown package format",
    )
    require(
        manifest["sourceCommit"] == source_sha
        and re.fullmatch(r"[a-f0-9]{40}", source_sha),
        "Source SHA mismatch",
    )
    require(manifest["profile"] == "REF-WIN-01", "Wrong target profile")
    require(
        manifest["version"] == read_json(ROOT / "package.json")["version"],
        "Application version mismatch",
    )
    legacy = manifest["format"] == 1
    require(
        manifest["runtime"] == (None if legacy else RUNTIME_REQUIREMENT)
        and manifest["installable"] is False
        and manifest["blockers"] == (LEGACY_BLOCKERS if legacy else BLOCKERS),
        "Unqualified runtime or altered prerequisite refused (I01)",
    )
    require(
        (directory / ("REFUSED.txt" if legacy else "PREREQUISITES.txt")).is_file()
        and (directory / "verification/verify-package.ps1").is_file(),
        "Required component missing",
    )
    require(manifest["targetRequires"] == [], "Network/Node/Docker requirement refused")
    require(
        manifest["files"] == inventory(directory), "Missing or altered package file"
    )
    expected_sources = source_records(source_sha)
    require(manifest["sourceFiles"] == expected_sources, "Source inventory mismatch")
    for entry in manifest["sourceFiles"]:
        path = safe_path(entry["path"])
        require(
            digest((directory / path).read_bytes()) == entry["sha256"],
            "Packaged source differs from Git SHA",
        )
    require(
        manifest["sourceTree"] == git("rev-parse", source_sha + "^{tree}").strip(),
        "Git source tree mismatch",
    )
    require(
        manifest["entrypoints"] == commands(e["path"] for e in expected_sources),
        "Production command missing",
    )
    frontend = frontend_contract(directory / "web", source_sha)
    require(
        digest((directory / "web/manifest.json").read_bytes())
        == manifest["inputs"]["frontendManifestSha256"],
        "Frontend receipt mismatch",
    )
    require(
        frontend["payloadSha256"] == manifest["inputs"]["frontendPayloadSha256"],
        "Frontend payload receipt mismatch",
    )
    require(
        digest((directory / "hosting/caddy/manifest.json").read_bytes())
        == manifest["inputs"]["caddyManifestSha256"],
        "Caddy receipt mismatch",
    )
    wheels = wheels_contract(directory / "python")
    require(len(wheels) == 15, "Incomplete wheel closure")
    caddy = verify_caddy(directory / "hosting/caddy")
    require(
        manifest["components"] == component_inventory(frontend, wheels, caddy),
        "Incomplete component provenance",
    )
    registered = {e["path"] for e in expected_sources}
    for entry in manifest["files"]:
        if entry["path"].endswith((".py", ".ps1")):
            require(
                entry["path"] in registered
                or entry["path"] == "verification/verify-package.ps1",
                "Unregistered executable source",
            )
        scan(directory / entry["path"], entry["path"])
    for path in (directory / "web").rglob("*"):
        if path.suffix in (".html", ".css"):
            text = path.read_text(encoding="utf-8")
            require(
                not re.search(
                    r"""(?:src\s*=|@import\s*|url\s*\()\s*["']?\s*(?:https?:)?//""",
                    text,
                    re.IGNORECASE,
                ),
                "Required CDN resource refused",
            )
    if not integrity_only:
        require(not legacy, "I01: legacy candidate refused for installation")
        require(runtime, "I01: external runtime missing")
        require(
            runtime_admission and runtime_admission_sha256,
            "I01: trusted runtime admission required",
        )
        require(os.name == "nt", "I01: runtime preflight requires Windows")
        shell = Path(os.environ["SystemRoot"]) / (
            "System32/WindowsPowerShell/v1.0/powershell.exe"
        )
        command = [
            str(shell),
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(ROOT / "scripts/distribution/verify-package.ps1"),
        ]
        options = {
            "Package": directory,
            "ManifestSha256": expected_sha256,
            "Source": source_sha,
            "Runtime": runtime,
            "RuntimeAdmission": runtime_admission,
            "RuntimeAdmissionSha256": runtime_admission_sha256,
        }
        for name, value in options.items():
            command.extend((f"-{name}", str(value)))
        subprocess.run(command, check=True)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--integrity-only", action="store_true")
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--runtime-admission", type=Path)
    parser.add_argument("--runtime-admission-sha256")
    args = parser.parse_args()
    try:
        manifest = verify(
            args.directory,
            args.manifest_sha256,
            args.source,
            args.integrity_only,
            runtime=args.runtime,
            runtime_admission=args.runtime_admission,
            runtime_admission_sha256=args.runtime_admission_sha256,
        )
        if args.integrity_only:
            print(f"PASS package integrity: {len(manifest['files'])} files")
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        subprocess.CalledProcessError,
    ) as error:
        print("REFUS " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
