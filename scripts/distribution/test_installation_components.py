"""The installer commits only verified work and can resume an interrupted attempt."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from installation_components import install
from installation_release import install_release
from package_common import inventory


class InstallationComponentsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.package = self.root / "package"
        for name in (
            "web/frontend/index.html",
            "web/frontend/assets/styles.css",
            "web/static/swagger-ui/NOTICE",
            "backend/manage.py",
            "python/requirements.txt",
        ):
            file = self.package / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(name, encoding="utf-8")
        self.package_files = inventory(self.package)
        self.paths = {
            name: self.root / name
            for name in ("releases", "logs", "frontend", "static", "runtime", "data")
        }
        for name in ("logs", "releases", "frontend", "static", "data"):
            self.paths[name].mkdir()
        self.database = self.paths["data"] / "existing.sqlite3"
        self.database.write_bytes(b"existing database")
        self.identity = {
            "sourceCommit": "b" * 40,
            "manifestSha256": "a" * 64,
            "runtimeAdmissionSha256": "c" * 64,
        }
        self.release = self.paths["releases"] / self.identity["manifestSha256"]
        self.verify = self.patch("verify_package", side_effect=self.verify_copy)
        self.patch("verify_wheels", return_value={"fixture": ("1", "hash")})
        self.wheels = self.patch(
            "install_verified_wheels", side_effect=self.install_fixture
        )

    def patch(self, name, **options):
        patcher = patch(f"installation_release.{name}", **options)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def verify_copy(self, path, manifest, source):
        if inventory(path) != self.package_files:
            raise ValueError("package file missing or changed")
        self.assertEqual(manifest, self.identity["manifestSha256"])
        self.assertEqual(source, self.identity["sourceCommit"])

    @staticmethod
    def install_fixture(wheelhouse, python, destination, locked):
        destination.mkdir()
        (destination / "fixture.py").write_text("DATA = 1", encoding="utf-8")

    def install(self):
        return install_release(
            self.package, {"paths": self.paths}, Path(sys.executable), self.identity
        )

    @staticmethod
    def steps(journal):
        return [json.loads(line)["step"] for line in journal.read_text().splitlines()]

    def test_success_and_relaunch_reuse_verified_release(self):
        release, first = self.install()
        same_release, second = self.install()
        self.assertEqual(release, same_release)
        self.assertEqual(self.database.read_bytes(), b"existing database")
        self.assertEqual(self.steps(first)[-1], "completed")
        self.assertIn("release-reused", self.steps(second))
        self.assertEqual(self.steps(second)[-1], "completed")
        self.assertEqual(self.wheels.call_count, 1)
        self.assertEqual(
            inventory(self.paths["frontend"]), inventory(self.package / "web/frontend")
        )
        self.assertEqual(
            inventory(self.paths["static"] / "swagger-ui"),
            inventory(self.package / "web/static/swagger-ui"),
        )

    def test_pip_failure_leaves_no_release_and_can_be_retried(self):
        def interrupted(*args):
            self.install_fixture(*args)
            raise subprocess.CalledProcessError(1, "offline pip")

        self.wheels.side_effect = interrupted
        with self.assertRaises(subprocess.CalledProcessError):
            self.install()
        self.assertEqual(list(self.paths["releases"].iterdir()), [])
        self.assertEqual(list(self.paths["frontend"].iterdir()), [])
        failed = next(self.paths["logs"].iterdir())
        self.assertEqual(self.steps(failed)[-1], "failed")
        self.assertNotIn("completed", self.steps(failed))
        self.wheels.side_effect = self.install_fixture
        self.assertEqual(self.steps(self.install()[1])[-1], "completed")

    def test_interrupt_after_release_publication_resumes_frontend(self):
        with (
            patch("installation_release.publish_assets", side_effect=KeyboardInterrupt),
            self.assertRaises(KeyboardInterrupt),
        ):
            self.install()
        self.assertTrue(self.release.is_dir())
        self.assertEqual(list(self.paths["frontend"].iterdir()), [])
        self.assertEqual(
            self.steps(next(self.paths["logs"].iterdir()))[-2:],
            ["release-published", "failed"],
        )
        self.assertIn("release-reused", self.steps(self.install()[1]))
        self.assertEqual(self.wheels.call_count, 1)

    def test_missing_package_component_prevents_success(self):
        (self.package / "backend/manage.py").unlink()
        with self.assertRaisesRegex(ValueError, "package file missing"):
            self.install()
        self.assertFalse(self.release.exists())
        self.assertEqual(self.steps(next(self.paths["logs"].iterdir()))[-1], "failed")
        self.wheels.assert_not_called()

    def test_altered_installed_dependency_prevents_reuse(self):
        self.install()
        (self.release / "site-packages/fixture.py").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "dependances"):
            self.install()
        self.assertEqual(
            (self.release / "site-packages/fixture.py").read_bytes(), b"changed"
        )

    def test_resume_conforming_asset_subset_without_replacing_directory(self):
        frontend = self.paths["frontend"]
        directory_id = frontend.stat().st_ino
        shutil.copyfile(
            self.package / "web/frontend/index.html", frontend / "index.html"
        )
        index_id = (frontend / "index.html").stat().st_ino
        self.install()
        self.assertEqual(frontend.stat().st_ino, directory_id)
        self.assertEqual((frontend / "index.html").stat().st_ino, index_id)
        self.assertTrue((frontend / "assets/styles.css").is_file())

    def test_divergent_frontend_is_preserved(self):
        self.install()
        index = self.paths["frontend"] / "index.html"
        index.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "assets existants divergents"):
            self.install()
        self.assertEqual(index.read_bytes(), b"changed")

    def test_public_entry_refuses_missing_admission_before_any_preparation(self):
        with (
            patch(
                "installation_components.verify_package",
                side_effect=[None, ValueError("I01")],
            ) as verify,
            patch(
                "installation_components.effective_configuration",
                return_value={"paths": self.paths},
            ),
            patch("installation_components.prepare_directories") as prepare,
        ):
            admission = self.root / "missing-admission.json"
            with self.assertRaisesRegex(ValueError, "I01"):
                install(
                    self.package,
                    "a" * 64,
                    "b" * 40,
                    self.root / "instance.json",
                    admission,
                    "c" * 64,
                )
        verify.assert_called_with(
            self.package,
            "a" * 64,
            "b" * 40,
            runtime=self.paths["runtime"],
            admission=(admission, "c" * 64),
        )
        prepare.assert_not_called()
        self.assertFalse(self.release.exists())
