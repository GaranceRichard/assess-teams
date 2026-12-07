"""Initialiser SQLite apres la preparation et la pose MESS."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from initialize_sqlite import Refusal
from installation_plan import effective_configuration, installation_directories, verify_package
from installation_release import check_release, pending_assets, reject_link
from package_common import require

WORKER = """
import sys
sys.path[:0] = [sys.argv[3], *sys.argv[1:3]]
from initialize_sqlite import initialize
sys.exit(initialize(*sys.argv[4:]))
"""

DIAGNOSTICS = {
    Refusal.CONFIGURATION: "configuration de production invalide ou inaccessible",
    Refusal.ACCESS: "fichier ou repertoire SQLite inaccessible en ecriture",
    Refusal.COMPATIBILITY: "base ou historique SQLite incompatible",
    Refusal.MIGRATION: "migrations SQLite interrompues ou incompletes",
    Refusal.BOOTSTRAP: "bootstrap Superadmin refuse",
    Refusal.COMMIT: "transaction SQLite non confirmee",
}


def initialize_database(
    backend, dependencies, configuration, database, python, bootstrap=None, *, mode=""
):
    """Run Django with the installed payload and dependencies, including on the bench."""
    environment = dict(
        os.environ,
        ASSESS_CONFIG_FILE=str(configuration),
        DJANGO_SETTINGS_MODULE="config.settings_production",
    )
    if os.name == "nt":
        system = Path(os.environ["SystemRoot"]) / "System32"
        environment["PATH"] = os.pathsep.join((str(python.parent), str(system)))
    result = subprocess.run(
        [
            str(python),
            "-I",
            "-S",
            "-B",
            "-c",
            WORKER,
            str(backend),
            str(dependencies),
            str(Path(__file__).resolve().parent),
            str(database),
            str(bootstrap) if bootstrap is not None else "",
            mode,
        ],
        cwd=python.parent,
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
    )
    require(
        result.returncode == 0,
        DIAGNOSTICS.get(result.returncode, "processus d'initialisation interrompu"),
    )


def initialize_installation(
    configuration, source, manifest, admission, admission_sha256, bootstrap=None
):
    require(re.fullmatch(r"[0-9a-f]{64}", manifest), "empreinte du manifeste invalide")
    document = effective_configuration(configuration)
    paths = document["paths"]
    require(
        all(path.is_dir() for path in installation_directories(document).values()),
        "repertoires MEP-060 absents ou inaccessibles",
    )
    release = paths["releases"] / manifest
    package = release / "package"
    runtime = paths["runtime"]
    reject_link(release)
    verify_package(
        package, manifest, source, runtime=runtime, admission=(admission, admission_sha256)
    )
    identity = {
        "sourceCommit": source,
        "manifestSha256": manifest,
        "runtimeAdmissionSha256": admission_sha256,
    }
    for name in ("installation.json", "site-packages"):
        reject_link(release / name)
    check_release(release, identity)
    for component, destination in (
        ("frontend", paths["frontend"]),
        ("static/swagger-ui", paths["static"] / "swagger-ui"),
    ):
        require(
            not pending_assets(package / "web" / component, destination),
            "pose des assets MEP-061 incomplete",
        )
    initialize_database(
        package / "backend",
        release / "site-packages",
        configuration,
        document["sqlite"]["file"],
        runtime / "python.exe",
        bootstrap,
    )
    return {
        **identity,
        "status": "initialized",
        "bootstrapRequested": bootstrap is not None,
        "targetQualification": "pending",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--configuration", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--runtime-admission", type=Path, required=True)
    parser.add_argument("--runtime-admission-sha256", required=True)
    parser.add_argument("--bootstrap-superadmin-file", type=Path)
    args = parser.parse_args()
    try:
        report = initialize_installation(
            args.configuration,
            args.source,
            args.manifest_sha256,
            args.runtime_admission,
            args.runtime_admission_sha256,
            args.bootstrap_superadmin_file,
        )
    except OSError:
        print("REFUS MEP-062: composant ou prerequis inaccessible", file=sys.stderr)
        return 1
    except (ImproperlyConfigured, ValueError) as error:
        # Configuration and step errors are controlled; a malformed receipt can
        # also raise a decoding error that must never enter the diagnostic.
        if type(error) not in (ImproperlyConfigured, ValueError):
            error = "composant ou prerequis invalide"
        print(f"REFUS MEP-062: {error}", file=sys.stderr)
        return 1
    except (KeyError, TypeError, KeyboardInterrupt):
        print("REFUS MEP-062: composant invalide ou initialisation interrompue", file=sys.stderr)
        return 1
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
