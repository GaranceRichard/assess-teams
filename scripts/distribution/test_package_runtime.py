"""Target preflight against real files without touching a production runtime."""

import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from package_common import (
    BLOCKERS,
    ROOT,
    RUNTIME_REQUIREMENT,
    digest,
    inventory,
    write_json,
)


@unittest.skipUnless(sys.platform == "win32", "Target preflight requires Windows")
class ExternalRuntimeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name)
        self.package = self.parent / "package"
        self.runtime = self.parent / "runtime"
        self.admission = self.parent / "admission.json"
        self.source = "a" * 40
        for name in (
            "LICENSE",
            "NOTICE",
            "PREREQUISITES.txt",
            "backend/manage.py",
            "backend/config/wsgi.py",
            "backend/config/installation.schema.json",
            "web/manifest.json",
            "python/requirements.txt",
            "hosting/caddy/caddy.exe",
            "hosting/caddy/LICENSE",
            "hosting/caddy/Go-LICENSE",
            "hosting/caddy/manifest.json",
            "web/static/swagger-ui/NOTICE",
            "verification/verify-package.ps1",
        ):
            file = self.package / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(name, encoding="utf-8")
        self.manifest = self.package / "manifest.json"
        entries = inventory(self.package)
        write_json(
            self.manifest,
            {
                "format": 2,
                "product": "assess-teams",
                "version": "0.0.0",
                "profile": "REF-WIN-01",
                "sourceCommit": self.source,
                "sourceTree": "b" * 40,
                "runtime": RUNTIME_REQUIREMENT,
                "installable": False,
                "blockers": BLOCKERS,
                "targetRequires": [],
                "files": entries,
                "sourceFiles": [entries[0]],
                "components": [{}] * 19,
            },
        )

    def preflight(self, *args):
        return subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy",
                "RemoteSigned",
                "-File",
                str(ROOT / "scripts/distribution/verify-package.ps1"),
                "-Package",
                str(self.package),
                "-ManifestSha256",
                digest(self.manifest.read_bytes()),
                "-Source",
                self.source,
                *args,
            ],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_package_integrity_succeeds_without_runtime_but_preflight_refuses(self):
        self.assertEqual(self.preflight("-IntegrityOnly").returncode, 0)
        result = self.preflight()
        self.assertEqual(result.returncode, 1)
        self.assertIn("external runtime missing", result.stderr)

    def test_runtime_requires_independent_admission_and_refuses_changes(self):
        self.runtime.mkdir()
        binary = self.runtime / "python.exe"
        shutil.copyfile(sys.executable, binary)
        args = ("-Runtime", str(self.runtime))
        self.assertIn(
            "trusted runtime admission required", self.preflight(*args).stderr
        )
        evidence = {
            "format": 1,
            "profile": "REF-WIN-01",
            "decision": "admitted",
            "runtimeRoot": str(self.runtime),
            "authority": "Test fixture",
            "reference": "Fixture only",
            "provenance": "Fixture only",
            "version": "3.12.10",
            "files": inventory(self.runtime),
        }
        write_json(self.admission, evidence)
        args += ("-RuntimeAdmission", str(self.admission), "-RuntimeAdmissionSha256")
        self.assertIn(
            "admission SHA-256 mismatch", self.preflight(*args, "0" * 64).stderr
        )
        result = self.preflight(*args, digest(self.admission.read_bytes()))
        self.assertEqual(result.returncode, 1)
        self.assertIn("incompatible runtime version", result.stderr)
        evidence["decision"] = "pending"
        evidence["version"] = "3.13.18"
        write_json(self.admission, evidence)
        result = self.preflight(*args, digest(self.admission.read_bytes()))
        self.assertEqual(result.returncode, 1)
        self.assertIn("runtime not admitted", result.stderr)
        evidence["decision"] = "admitted"
        write_json(self.admission, evidence)
        with binary.open("ab") as stream:
            stream.write(b"altered")
        result = self.preflight(*args, digest(self.admission.read_bytes()))
        self.assertEqual(result.returncode, 1)
        self.assertIn("altered I01: runtime file", result.stderr)

    def test_wrong_machine_refused_even_with_matching_hashes(self):
        self.runtime.mkdir()
        pe = bytearray(Path(sys.executable).read_bytes())
        offset = struct.unpack_from("<I", pe, 60)[0]
        struct.pack_into("<H", pe, offset + 4, 0x14C)
        (self.runtime / "python.exe").write_bytes(pe)
        (self.runtime / "python313.dll").write_bytes(pe)
        write_json(
            self.admission,
            {
                "format": 1,
                "profile": "REF-WIN-01",
                "decision": "admitted",
                "runtimeRoot": str(self.runtime),
                "authority": "Test fixture",
                "reference": "Fixture only",
                "provenance": "Fixture only",
                "version": "3.13.18",
                "files": inventory(self.runtime),
            },
        )
        result = self.preflight(
            "-Runtime",
            str(self.runtime),
            "-RuntimeAdmission",
            str(self.admission),
            "-RuntimeAdmissionSha256",
            digest(self.admission.read_bytes()),
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("incompatible runtime machine", result.stderr)
