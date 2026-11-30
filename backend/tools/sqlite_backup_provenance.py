"""Compare captured references without reading the original filesystem."""

import ntpath
import posixpath
from pathlib import PureWindowsPath

from tools.sqlite_backup_files import require

LEGACY_FIELDS = {"files", "source", "runtime", "backup_milliseconds", "nonce"}


def configuration_references(document):
    return {
        "sqlite.file": document["sqlite"]["file"],
        **{f"secrets.{name}": value for name, value in document["secrets"].items()},
        **{
            f"http.{name}": document["http"][name]
            for name in ("certificate_file", "private_key_file")
        },
    }


def capture_references(original, resolved):
    actual = configuration_references(resolved)
    return {
        name: {"declared": value, "source": str(actual[name])}
        for name, value in configuration_references(original).items()
    }


def legacy_normalizer(configuration_source):
    # The path syntax is that of the captured instance, even when verifying on another OS.
    require(isinstance(configuration_source, str), "INVENTORY_REFUSED")
    syntax = ntpath if PureWindowsPath(configuration_source).drive else posixpath
    require(syntax.isabs(configuration_source), "PROVENANCE_UNSUPPORTED")
    base = syntax.dirname(configuration_source)

    def normalize(value):
        require(isinstance(value, str), "INVENTORY_REFUSED")
        return syntax.normcase(syntax.normpath(syntax.join(base, value.replace("\\", "/"))))

    return normalize


def verify_provenance(document, configuration, private, records):
    declared = configuration_references(document)
    saved = [r["source"] for r in records if r["kind"] == "private"]
    if private.keys() == LEGACY_FIELDS:
        normalize = legacy_normalizer(configuration["source"])
        expected = {name: normalize(value) for name, value in declared.items()}
        require(
            expected.pop("sqlite.file") == normalize(private["source"])
            and list(expected.values()) == [normalize(value) for value in saved],
            "PROVENANCE_UNSUPPORTED",
        )
        return

    references = private["references"]
    require(
        isinstance(references, dict) and references.keys() == declared.keys(), "PROVENANCE_MISMATCH"
    )
    expected = {}
    for name, value in declared.items():
        reference = references[name]
        require(
            isinstance(reference, dict)
            and reference.keys() == {"declared", "source"}
            and reference["declared"] == value
            and isinstance(reference["source"], str),
            "PROVENANCE_MISMATCH",
        )
        expected[name] = reference["source"]
    require(expected.pop("sqlite.file") == private["source"], "PROVENANCE_MISMATCH")
    require(list(expected.values()) == saved, "INCOMPLETE_CONFIGURATION")
