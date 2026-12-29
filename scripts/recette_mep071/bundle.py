"""Build the separate recipe ZIP on the contribution host and verify it offline."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from inputs import SHA, SOURCE, digest, read_json, require

MODULES = (
    "actions.py",
    "backup_handoff.py",
    "boundaries.py",
    "bundle.py",
    "campaign.py",
    "cases.py",
    "checks.py",
    "contention.py",
    "drain.py",
    "http_client.py",
    "inputs.py",
    "inspect_db.py",
    "metrics.py",
    "observe.py",
    "peers.py",
    "reconcile_o07.py",
    "run.py",
    "scenarios.py",
    "snapshot.py",
    "tec09.py",
    "tec09_boundaries.py",
    "tec09_effects.py",
    "workload.py",
)
DOCUMENTS = (
    "guide-remise.md",
    "interfaces-mess.md",
    "revue-v1.0.0.md",
    "validation-banc.md",
    "instruments.md",
    "matrice.md",
    "mode-operatoire.md",
    "protocole.md",
    "pv.md",
)
LEGAL = ("LICENSE", "NOTICE")
VERSION = "1.1.0-rc1"
DATE = (2026, 12, 29, 0, 0, 0)


def inventory(source_sha, files):
    require(SOURCE.fullmatch(source_sha), "SOURCE_SHA")
    return {
        "format": 1,
        "instrument": "MEP-071",
        "version": VERSION,
        "source_sha": source_sha,
        "files": [
            {
                "path": name,
                "bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
            }
            for name, content in sorted(files.items())
        ],
    }


def verify(root, expected):
    manifest = root / "manifest.json"
    require(SHA.fullmatch(expected) and digest(manifest) == expected, "MANIFEST_SHA256")
    data = read_json(manifest)
    require(
        data["format"] == 1
        and data["instrument"] == "MEP-071"
        and data["version"] == VERSION,
        "MANIFEST_FORMAT",
    )
    paths = [entry["path"] for entry in data["files"]]
    require(sorted(paths) == sorted(MODULES + DOCUMENTS + LEGAL), "MANIFEST_FILES")
    allowed = set(paths) | {"manifest.json"}
    require({path.name for path in root.iterdir()} == allowed, "UNEXPECTED_BUNDLE_FILE")
    for entry in data["files"]:
        path = root / entry["path"]
        require(path.resolve() == path and path.is_file(), "BUNDLE_FILE_PATH")
        require(
            path.stat().st_size == entry["bytes"] and digest(path) == entry["sha256"],
            "BUNDLE_FILE_SHA256",
        )
    require(SOURCE.fullmatch(data["source_sha"]), "SOURCE_SHA")
    return data["source_sha"]


def write_zip(output, files, manifest):
    with ZipFile(
        output, mode="x", compression=ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for name, content in sorted(files.items()):
            archive.writestr(
                ZipInfo(name, DATE), content, ZIP_DEFLATED, compresslevel=9
            )
        archive.writestr(
            ZipInfo("manifest.json", DATE), manifest, ZIP_DEFLATED, compresslevel=9
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-sha", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(SOURCE.fullmatch(args.source_sha), "SOURCE_SHA")
    root = Path(__file__).resolve().parents[2]
    sources = {name: "scripts/recette_mep071/" + name for name in MODULES}
    sources.update({name: "docs/quality/mep-071/" + name for name in DOCUMENTS})
    sources.update({name: name for name in LEGAL})
    files = {
        name: subprocess.check_output(
            ["git", "-C", str(root), "show", f"{args.source_sha}:{path}"]
        )
        for name, path in sources.items()
    }
    data = inventory(args.source_sha, files)
    manifest = (json.dumps(data, sort_keys=True, indent=2) + "\n").encode()
    write_zip(args.output, files, manifest)
    print(
        json.dumps(
            {
                "archive_sha256": digest(args.output),
                "manifest_sha256": hashlib.sha256(manifest).hexdigest(),
            }
        )
    )


if __name__ == "__main__":
    main()
