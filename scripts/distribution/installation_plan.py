"""Planifier MEP-060 sur le poste de preparation, en lecture seule."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from package_common import ROOT, digest, require

sys.path.insert(0, str(ROOT / "backend"))
from config.installation import load_installation_document


def verify_package(package, manifest_sha256, source):
    require(os.name == "nt", "MEP-060: poste de preparation Windows requis")
    shell = (
        Path(os.environ["SystemRoot"])
        / "System32/WindowsPowerShell/v1.0/powershell.exe"
    )
    result = subprocess.run(
        [
            str(shell),
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(ROOT / "scripts/distribution/verify-package.ps1"),
            "-Package",
            str(package),
            "-ManifestSha256",
            manifest_sha256,
            "-Source",
            source,
            "-IntegrityOnly",
        ],
        capture_output=True,
        check=False,
    )
    require(result.returncode == 0, "MEP-060: integrite du package refusee")
    content = (package / "manifest.json").read_bytes()
    require(
        digest(content) == manifest_sha256, "MEP-060: empreinte du manifeste divergente"
    )
    require(json.loads(content).get("format") == 2, "MEP-060: format applicatif requis")


def plan(package, manifest_sha256, source, configuration):
    verify_package(Path(package), manifest_sha256, source)
    _, document = load_installation_document(
        dict(os.environ, ASSESS_CONFIG_FILE=str(configuration)),
    )
    paths = document["paths"]
    return {
        "sourceCommit": source,
        "manifestSha256": manifest_sha256,
        "directories": {
            name: {"path": str(path), "presentOnPreparationHost": path.is_dir()}
            for name, path in paths.items()
            if name != "runtime"
        },
        "runtime": {"path": str(paths["runtime"]), "provisioning": "customer"},
        "targetQualification": "pending",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--configuration", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = plan(
            args.package, args.manifest_sha256, args.source, args.configuration
        )
    except (ImproperlyConfigured, OSError, ValueError) as error:
        print(f"REFUS {error}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
