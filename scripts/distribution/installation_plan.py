"""Planifier ou preparer les repertoires du package MEP-060."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

from django.core.exceptions import ImproperlyConfigured
from package_common import ROOT, digest, require

sys.path.insert(0, str(ROOT / "backend"))
from config.installation import load_installation, load_installation_document
from config.installation_paths import overlaps


def verify_package(package, manifest_sha256, source, *, runtime=None, admission=None):
    require(os.name == "nt", "MEP-060: poste de preparation Windows requis")
    shell = (
        Path(os.environ["SystemRoot"])
        / "System32/WindowsPowerShell/v1.0/powershell.exe"
    )
    verifier = ROOT / "verification/verify-package.ps1"
    if not verifier.is_file():
        verifier = ROOT / "scripts/distribution/verify-package.ps1"
    command = [
        str(shell),
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(verifier),
        "-Package",
        str(package),
        "-ManifestSha256",
        manifest_sha256,
        "-Source",
        source,
    ]
    if runtime is None:
        command.append("-IntegrityOnly")
        failure = "MEP-060: integrite du package refusee"
    else:
        command.extend(
            (
                "-Runtime",
                str(runtime),
                "-RuntimeAdmission",
                str(admission[0]),
                "-RuntimeAdmissionSha256",
                admission[1],
            )
        )
        failure = "I01: precontrole du runtime externe ou du package refuse"
    result = subprocess.run(command, capture_output=True, check=False)
    require(result.returncode == 0, failure)
    content = (package / "manifest.json").read_bytes()
    require(
        digest(content) == manifest_sha256, "MEP-060: empreinte du manifeste divergente"
    )
    require(json.loads(content).get("format") == 2, "MEP-060: format applicatif requis")


def installation_directories(document):
    directories = {
        name: path for name, path in document["paths"].items() if name != "runtime"
    }
    database_parent = document["sqlite"]["file"].parent
    if database_parent != directories["data"]:
        directories["sqliteParent"] = database_parent
    return directories


def writable_ancestor(path):
    while not path.exists():
        require(path != path.parent, "MEP-060: racine de destination absente")
        path = path.parent
    require(path.is_dir(), "MEP-060: ancetre de destination invalide")
    return path


def prepare_directories(package, directories):
    require(
        not any(overlaps(path, package) for path in directories.values()),
        "MEP-060: collision avec le package verifie",
    )
    ancestors = {writable_ancestor(path) for path in directories.values()}
    try:
        for ancestor in sorted(ancestors):
            probe = ancestor / f".assess-preflight-{uuid4().hex}"
            probe.mkdir()
            try:
                marker = probe / "write-test"
                marker.touch(exist_ok=False)
                marker.unlink()
            finally:
                probe.rmdir()
    except OSError:
        raise ValueError("MEP-060: droits de preparation insuffisants") from None
    for path in sorted(
        set(directories.values()), key=lambda item: (len(item.parts), item)
    ):
        path.mkdir(parents=True, exist_ok=True)


def effective_configuration(configuration):
    environment = dict(os.environ, ASSESS_CONFIG_FILE=str(configuration))
    return load_installation(environment)["INSTALLATION"]


def plan(package, manifest_sha256, source, configuration, *, prepare=False):
    package = Path(package).absolute()
    verify_package(package, manifest_sha256, source)
    if prepare:
        document = effective_configuration(configuration)
    else:
        _, document = load_installation_document(
            dict(os.environ, ASSESS_CONFIG_FILE=str(configuration))
        )
    directories = installation_directories(document)
    if prepare:
        prepare_directories(package.resolve(), directories)
    paths = document["paths"]
    return {
        "sourceCommit": source,
        "manifestSha256": manifest_sha256,
        "directories": {
            name: {"path": str(path), "presentOnPreparationHost": path.is_dir()}
            for name, path in directories.items()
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
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    try:
        report = plan(
            args.package,
            args.manifest_sha256,
            args.source,
            args.configuration,
            prepare=args.prepare,
        )
    except OSError:
        print(
            "REFUS MEP-060: acces au package ou aux destinations impossible",
            file=sys.stderr,
        )
        return 1
    except (ImproperlyConfigured, ValueError) as error:
        print(f"REFUS {error}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
