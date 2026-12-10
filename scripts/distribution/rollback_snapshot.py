"""Validate the exact O06 inventory and delegate the fresh SQLite copy to O08."""

import json
from functools import partial
from pathlib import Path

RESTORE = """
import json
import sys
from pathlib import Path

sys.path[0] = sys.argv[1]
sys.path.insert(0, sys.argv[2])
from rollback_snapshot import install_snapshot
from tools.sqlite_backup_files import BackupError

bundle, configuration, application, origin, clone_release = map(Path, sys.argv[3:8])
options = json.load(sys.stdin)
try:
    report = install_snapshot(bundle, configuration, application, origin, clone_release, options)
except BackupError as error:
    report = {"status": "refused", "reason": str(error)}
print(json.dumps(report))
"""

RELOCATIONS = {
    "paths": None,
    "sqlite": ("file",),
    "http": ("origin", "certificate_file", "private_key_file", "hosts", "csrf_origins"),
    "services": ("account", "api_port"),
}


def configuration_delta(original, clone):
    def values(document):
        normalized = dict(document)
        for name, ignored in RELOCATIONS.items():
            normalized[name] = {
                key: value
                for key, value in document[name].items()
                if ignored and key not in ignored
            }
        normalized["secrets"] = sorted(document["secrets"])
        return normalized

    from tools.sqlite_backup_files import require

    require(values(original) == values(clone), "configuration-incompatible")


def captured_file(bundle, records, source, expected=None):
    from tools.sqlite_backup_files import digest, require

    matches = [record for record in records if Path(record["source"]) == source]
    require(len(matches) == 1, "upgrade-inventory-mismatch")
    record = matches[0]
    file = bundle / record["path"]

    require(digest(file) == record["sha256"], "upgrade-inventory-mismatch")
    require(expected is None or record["sha256"] == expected, "upgrade-inventory-mismatch")
    return file


def verify_origin(bundle, records, configuration, state, options):
    from config.installation import read_document
    from tools.sqlite_backup_files import digest, require

    control = state / "cycle.json"
    caddy = state / "frontend/caddy.json"
    plan = read_document(captured_file(bundle, records, control))
    require(plan["identity"] == options["previous"], "previous-cycle-identity")
    require(
        Path(plan["configuration"]) == Path(options["source_configuration"]),
        "previous-cycle-configuration",
    )
    config = next(record for record in records if record["kind"] == "configuration")
    require(Path(config["source"]) == Path(plan["configuration"]), "previous-cycle-configuration")
    config_file = captured_file(bundle, records, Path(plan["configuration"]), digest(configuration))
    require(digest(config_file) == plan["configurationSha256"], "previous-cycle-configuration")
    require(digest(caddy) == plan["frontendSha256"], "previous-frontend-configuration")
    captured_file(bundle, records, caddy, plan["frontendSha256"])
    return Path(plan["release"]), (control, caddy), config_file


def validate_destination(bundle, private, configuration, application, files, confirmed, *, context):
    from config.installation import read_document
    from tools.sqlite_backup_files import require
    from tools.sqlite_restore_destination import verify_destination

    state, release, options = context
    records = private["files"]
    previous, archived, saved = verify_origin(
        bundle, records, Path(options["source_configuration"]), state, options
    )
    configuration_delta(read_document(saved), read_document(configuration))
    # The captured cycle and Caddy configuration are provenance. The clone has
    # its own control files. All other required files must match the closed lot.
    filtered = [entry for entry in records if Path(entry["source"]) not in archived]
    external = iter(files)
    required = []
    for entry in filtered:
        if entry["kind"] != "required":
            continue
        source = Path(entry["source"])
        if source.is_relative_to(previous):
            required.append(release / source.relative_to(previous))
        else:
            destination = next(external, None)
            require(destination is not None, "required-files-mismatch")
            required.append(destination)
    require(next(external, None) is None, "required-files-mismatch")
    return verify_destination(
        bundle,
        private,
        configuration,
        application,
        required,
        confirmed,
        required_records=filtered,
        shared_runtime=Path(options["runtime"]),
    )


def install_snapshot(bundle, configuration, application, state, release, options):
    from tools.sqlite_restore import restore

    return restore(
        bundle,
        options["point"],
        options["manifest"],
        configuration,
        application,
        [Path(path) for path in options["required"]],
        True,
        reference_backend=application,
        destination_check=partial(validate_destination, context=(state, release, options)),
    )


def recover_snapshot(args, bundle, configuration, source_configuration, release, runtime, previous):
    from cycle_windows import CycleError
    from package_common import ROOT
    from upgrade_release import run_installed

    options = {
        "point": args.point,
        "manifest": args.backup_sha256,
        "source_configuration": str(source_configuration),
        "runtime": str(runtime),
        "previous": previous,
        "required": [str(path) for path in args.required_file],
    }
    result = json.loads(
        run_installed(
            release,
            runtime / "python.exe",
            configuration,
            RESTORE,
            ROOT / "backend",
            Path(__file__).resolve().parent,
            bundle,
            configuration,
            release / "package/backend",
            args.state,
            release,
            input_text=json.dumps(options),
        )
    )
    if result["status"] != "restored":
        raise CycleError(result["reason"])
    return result
