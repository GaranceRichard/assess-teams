"""Poser le package applicatif avec le runtime externe admis par MEP-024."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from installation_plan import (
    effective_configuration,
    installation_directories,
    prepare_directories,
    verify_package,
)
from installation_release import install_release


def install(
    package, manifest_sha256, source, configuration, admission, admission_sha256
):
    package = package.absolute()
    verify_package(package, manifest_sha256, source)
    document = effective_configuration(configuration)
    runtime = document["paths"]["runtime"]
    verify_package(
        package,
        manifest_sha256,
        source,
        runtime=runtime,
        admission=(admission, admission_sha256),
    )
    prepare_directories(package.resolve(), installation_directories(document))
    identity = {
        "sourceCommit": source,
        "manifestSha256": manifest_sha256,
        "runtimeAdmissionSha256": admission_sha256,
    }
    release, journal = install_release(
        package, document, runtime / "python.exe", identity
    )
    return {
        **identity,
        "release": str(release),
        "journal": str(journal),
        "status": "installed",
        "targetQualification": "pending",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--configuration", type=Path, required=True)
    parser.add_argument("--runtime-admission", type=Path, required=True)
    parser.add_argument("--runtime-admission-sha256", required=True)
    args = parser.parse_args()
    try:
        report = install(
            args.package,
            args.manifest_sha256,
            args.source,
            args.configuration,
            args.runtime_admission,
            args.runtime_admission_sha256,
        )
    except (ImproperlyConfigured, ValueError) as error:
        print(f"REFUS {error}", file=sys.stderr)
        return 1
    except (OSError, subprocess.SubprocessError, KeyboardInterrupt):
        print(
            "REFUS MEP-061: pose interrompue ou composant inaccessible", file=sys.stderr
        )
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
