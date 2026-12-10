"""Check the allowlist and the wheel used to start offline tooling."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import test_package_runtime
from package_common import ROOT, digest, inventory, read_json, write_json
from package_sources import source_paths
from package_tooling import PIP_WHEEL, ROLLBACK_SOURCES, TOOL_SOURCES, verified_pip


class PackageToolingTests(unittest.TestCase):
    def test_selects_only_complete_tooling_from_the_candidate(self):
        core = {"backend/config/wsgi.py", "backend/config/installation.schema.json"}
        excluded = "scripts/distribution/package_assemble.py"
        with patch(
            "package_sources.git",
            side_effect=["\n".join(core | TOOL_SOURCES | {excluded}), "'rollback'"],
        ):
            selected = set(source_paths("a" * 40))
        self.assertTrue(TOOL_SOURCES <= selected)
        self.assertNotIn(excluded, selected)
        with (
            patch(
                "package_sources.git",
                side_effect=["\n".join(core | (TOOL_SOURCES - ROLLBACK_SOURCES)), "'rollback'"],
            ),
            self.assertRaisesRegex(ValueError, "Incomplete target tooling"),
        ):
            source_paths("a" * 40)

    def test_keeps_historical_consolidated_packages_verifiable(self):
        core = {"backend/config/wsgi.py", "backend/config/installation.schema.json"}
        legacy = TOOL_SOURCES - ROLLBACK_SOURCES
        with patch("package_sources.git", side_effect=["\n".join(core | legacy), "'upgrade'"]):
            self.assertTrue(legacy <= set(source_paths("a" * 40)))

    def test_pip_runs_from_the_exact_wheel_without_site_packages(self):
        wheel = verified_pip(ROOT)
        with ZipFile(wheel) as archive:
            self.assertIn("pip-26.3.dist-info/licenses/LICENSE.txt", archive.namelist())
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-S",
                "-B",
                str(ROOT / "scripts/distribution/offline_pip.py"),
                str(wheel),
                "--version",
            ],
            capture_output=True,
            check=True,
            text=True,
        )
        self.assertIn(wheel.name, result.stdout)
        self.assertIn("NETWORK_ATTEMPTS=0", result.stdout)

    def test_altered_pip_is_refused_before_import(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            wheel = parent / PIP_WHEEL
            wheel.parent.mkdir(parents=True)
            shutil.copyfile(verified_pip(ROOT), wheel)
            with wheel.open("ab") as archive:
                archive.write(b"altered")
            with self.assertRaisesRegex(ValueError, "Tooling pip wheel hash mismatch"):
                verified_pip(parent)

    @unittest.skipUnless(sys.platform == "win32", "Launcher requires Windows")
    def test_tool_launcher_preserves_the_admission_gate_and_tool_output(self):
        fixture = test_package_runtime.ExternalRuntimeTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        launcher = fixture.package / "scripts/distribution/invoke-package.ps1"
        launcher.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "scripts/distribution/invoke-package.ps1", launcher)
        runner = launcher.with_name("package_tool.py")
        runner.write_text("print('tool report')\n", encoding="utf-8")
        manifest = read_json(fixture.manifest)
        manifest["files"] = inventory(fixture.package)
        write_json(fixture.manifest, manifest)

        def invoke(verifier, runtime):
            return subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "RemoteSigned",
                    "-File",
                    str(launcher),
                    "-Verifier",
                    str(verifier),
                    "-Source",
                    fixture.source,
                    "-ManifestSha256",
                    digest(fixture.manifest.read_bytes()),
                    "-Runtime",
                    str(runtime),
                    "-RuntimeAdmission",
                    str(fixture.admission),
                    "-RuntimeAdmissionSha256",
                    "0" * 64,
                    "-Tool",
                    "rollback",
                ],
                capture_output=True,
                text=True,
                check=False,
            )

        verifier = ROOT / "scripts/distribution/verify-package.ps1"
        result = invoke(verifier, fixture.runtime)
        fixture.assert_refused(result, "external runtime missing")
        self.assertEqual(result.stdout, "")

        fake_verifier = fixture.parent / "test-verifier.ps1"
        fake_verifier.write_text("Write-Host 'preflight fixture'\nexit 0\n", encoding="utf-8")
        result = invoke(fake_verifier, Path(sys.executable).parent)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "tool report")
