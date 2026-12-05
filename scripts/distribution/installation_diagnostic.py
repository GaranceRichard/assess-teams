"""Diagnostiquer une installation MESS dont le service HTTPS a ete lance explicitement."""

import argparse
import json
import re
import sys
from pathlib import Path

from diagnostic_http import HttpsProbe, check_frontend, check_health, check_schema, check_static
from diagnostic_runtime import RuntimeCheck, check_runtime
from installation_plan import effective_configuration, installation_directories, verify_package
from installation_release import check_release, pending_assets, reject_link
from package_common import require

CHECKS = {
    10: ("configuration", "Verifier la configuration MEP-021, TLS et les chemins MEP-060."),
    11: ("admission", "Verifier le manifeste MEP-024 et l'admission I01 du runtime."),
    12: ("components", "Verifier le recu MEP-061, les wheels et les copies React et Swagger."),
    RuntimeCheck.STARTUP: ("runtime", "Verifier le demarrage de Django avec les wheels posees."),
    RuntimeCheck.MIGRATIONS: ("migrations", "Verifier sqlite.file et le plan MEP-062."),
    RuntimeCheck.ACCOUNT: ("initialAccount", "Verifier le Superadmin via MEP-062."),
    RuntimeCheck.WORKERS: ("workers", "Verifier les commandes Django de la recette."),
    30: ("health", "Verifier le frontal HTTPS, la confiance TLS, le serveur API et SQLite."),
    31: ("openapi", "Verifier le routage de /api/schema/ et la generation du contrat OpenAPI."),
    32: ("frontend", "Verifier le routage React et la racine frontend de la version installee."),
    33: ("static", "Verifier la collecte et le service des fichiers Swagger, admin et DRF."),
}


def new_report(scope):
    return {"status": "failed", "scope": scope, "targetQualification": "pending", "checks": []}


def record(report, code, passed):
    name, action = CHECKS[code]
    check = {"check": name, "status": "passed" if passed else "failed"}
    if not passed:
        check.update(code=int(code), action=action)
    report["checks"].append(check)


def run_probe(report, code, action):
    try:
        action()
    except (Exception, KeyboardInterrupt):
        # Downstream messages, including response bodies and paths, can contain secrets.
        record(report, code, False)
        return False
    record(report, code, True)
    return True


def configuration_summary(document):
    return {
        "contractVersion": document["version"],
        "transport": "https",
        "trustedProxyCount": len(document["http"].get("proxies", [])),
        "databaseEngine": "sqlite",
        "deliveryIntervalSeconds": document["services"]["delivery_seconds"],
        "smtpAuthenticated": "smtp_credential_file" in document["secrets"],
    }


def prepared_configuration(configuration):
    document = effective_configuration(configuration)
    require(all(path.is_dir() for path in installation_directories(document).values()), "")
    require(
        all(document["http"][key].is_file() for key in ("certificate_file", "private_key_file")), ""
    )
    return document


def check_components(release, identity, paths):
    for name in ("package", "installation.json", "site-packages"):
        reject_link(release / name)
    check_release(release, identity)
    package = release / "package" / "web"
    require(not pending_assets(package / "frontend", paths["frontend"]), "")
    require(not pending_assets(package / "static/swagger-ui", paths["static"] / "swagger-ui"), "")


def diagnose_prepared(report, configuration, document, identity, ca_file=None):
    """Check a prepared release. The bench invokes this after its separate verified pose."""
    paths = document["paths"]
    release = paths["releases"] / identity["manifestSha256"]
    if not run_probe(report, 12, lambda: check_components(release, identity, paths)):
        return report
    report["version"] = identity
    dependencies = release / "site-packages"
    failure = check_runtime(
        release / "package/backend",
        dependencies,
        configuration,
        document["sqlite"]["file"],
        paths["runtime"] / "python.exe",
    )
    for code in RuntimeCheck:
        record(report, code, code != failure)
        if code == failure:
            return report
    try:
        probe = HttpsProbe(document["http"]["origin"], ca_file)
        check_health(probe)
    except (Exception, KeyboardInterrupt):
        record(report, 30, False)
        return report
    record(report, 30, True)
    probes = (
        (31, lambda: check_schema(probe)),
        (32, lambda: check_frontend(probe, paths["frontend"])),
        (33, lambda: check_static(probe, paths["static"], dependencies)),
    )
    results = [run_probe(report, code, action) for code, action in probes]
    if all(results):
        report["status"] = "passed"
    return report


def diagnose_installation(
    configuration, source, manifest, admission, admission_sha256, ca_file=None
):
    report = new_report("installation")
    try:
        document = prepared_configuration(configuration)
        report["configuration"] = configuration_summary(document)
    except (Exception, KeyboardInterrupt):
        record(report, 10, False)
        return report
    record(report, 10, True)

    def check_admission():
        require(re.fullmatch(r"[0-9a-f]{40}", source), "")
        for value in (manifest, admission_sha256):
            require(re.fullmatch(r"[0-9a-f]{64}", value), "")
        paths = document["paths"]
        release = paths["releases"] / manifest
        reject_link(release)
        reject_link(release / "package")
        verify_package(
            release / "package",
            manifest,
            source,
            runtime=paths["runtime"],
            admission=(admission, admission_sha256),
        )

    if not run_probe(report, 11, check_admission):
        return report
    identity = {
        "sourceCommit": source,
        "manifestSha256": manifest,
        "runtimeAdmissionSha256": admission_sha256,
    }
    report["version"] = identity
    return diagnose_prepared(report, configuration, document, identity, ca_file)


class DiagnosticParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Arguments MEP-025 invalides. Consulter --help.\n")


def main():
    parser = DiagnosticParser(prog="installation_diagnostic.py", description=__doc__)
    parser.add_argument("--configuration", type=Path, required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--runtime-admission", type=Path, required=True)
    parser.add_argument("--runtime-admission-sha256", required=True)
    parser.add_argument("--ca-file", type=Path, help="Autorite TLS privee au format PEM.")
    args = parser.parse_args()
    report = diagnose_installation(
        args.configuration,
        args.source,
        args.manifest_sha256,
        args.runtime_admission,
        args.runtime_admission_sha256,
        args.ca_file,
    )
    print(json.dumps(report, indent=2))
    return next((check["code"] for check in report["checks"] if "code" in check), 0)


if __name__ == "__main__":
    sys.exit(main())
