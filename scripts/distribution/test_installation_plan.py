"""Installation preparation leaves the supplied paths and files untouched."""

import json
import os
import re
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from installation_plan import plan
from package_common import ROOT


class InstallationPlanTests(unittest.TestCase):
    def setUp(self):
        system_temp = (
            Path(os.environ["LOCALAPPDATA"]) / "Temp"
            if os.name == "nt"
            else Path("/tmp")
        )
        temporary = tempfile.TemporaryDirectory(
            prefix="assess-mep060-", dir=system_temp
        )
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        text = (ROOT / "docs/operations/configuration/unique-examples.md").read_text(
            "utf-8"
        )
        self.document = json.loads(
            re.search(r"```json\n(.*?)\n```", text, re.DOTALL)[1]
        )
        self.document["paths"] = {name: name for name in self.document["paths"]}
        self.document["sqlite"]["file"] = "data/assess.sqlite3"
        self.config = self.root / "instance.json"
        self.save()

    def save(self):
        self.config.write_text(json.dumps(self.document), encoding="utf-8")

    def prepare(self, *, create=False):
        return plan(
            self.root / "package", "a" * 64, "b" * 40, self.config, prepare=create
        )

    def provision_secret(self):
        secret_file = self.root / self.document["secrets"]["django_key_file"]
        secret_file.parent.mkdir()
        secret_file.write_text(secrets.token_urlsafe(48), encoding="utf-8")
        return secret_file

    @patch("installation_plan.verify_package")
    def test_repeatable_plan_with_missing_runtime_and_secret_files(self, check):
        data = self.root / "data"
        data.mkdir()
        database = data / "assess.sqlite3"
        database.write_bytes(b"existing database fixture")
        previous = sorted(self.root.rglob("*"))
        report = self.prepare()
        self.assertEqual(self.prepare(), report)
        self.assertEqual(check.call_count, 2)
        self.assertEqual(sorted(self.root.rglob("*")), previous)
        self.assertEqual(database.read_bytes(), b"existing database fixture")
        self.assertEqual(report["runtime"]["provisioning"], "customer")
        self.assertNotIn("runtime", report["directories"])
        self.assertTrue(report["directories"]["data"]["presentOnPreparationHost"])
        self.assertFalse(report["directories"]["logs"]["presentOnPreparationHost"])
        self.assertEqual(report["targetQualification"], "pending")
        self.assertNotIn("django.key", json.dumps(report))

    @patch("installation_plan.verify_package")
    def test_colliding_configuration_fails_before_directory_changes(self, _):
        self.document["paths"]["logs"] = self.document["paths"]["data"]
        self.save()
        with self.assertRaisesRegex(ImproperlyConfigured, "collision"):
            self.prepare()
        self.assertEqual(list(self.root.iterdir()), [self.config])

    @patch("installation_plan.verify_package", side_effect=ValueError("integrite"))
    def test_failed_package_verification_precedes_configuration_read(self, check):
        self.config.unlink()
        with self.assertRaisesRegex(ValueError, "integrite"):
            self.prepare()
        check.assert_called_once_with(self.root / "package", "a" * 64, "b" * 40)

    @patch("installation_plan.verify_package")
    def test_preparation_is_idempotent_and_preserves_private_files(self, _):
        secret = self.provision_secret()
        self.document["sqlite"]["file"] = "data/local/assess.sqlite3"
        self.save()
        first = self.prepare(create=True)
        database = self.root / self.document["sqlite"]["file"]
        database.write_bytes(b"existing database fixture")
        original = {file: file.read_bytes() for file in (self.config, secret, database)}
        self.assertEqual(self.prepare(create=True), first)
        self.assertTrue(
            all(
                entry["presentOnPreparationHost"]
                for entry in first["directories"].values()
            )
        )
        self.assertFalse((self.root / "runtime").exists())
        self.assertNotIn(secret.read_text(), json.dumps(first))
        self.assertEqual({file: file.read_bytes() for file in original}, original)

    @patch("installation_plan.verify_package")
    def test_effective_configuration_refused_before_any_preparation(self, _):
        self.provision_secret()
        self.document["http"]["origin"] = "http://assess-teams.test"
        self.save()
        before = sorted(self.root.rglob("*"))
        with self.assertRaises(ImproperlyConfigured):
            self.prepare(create=True)
        self.assertEqual(sorted(self.root.rglob("*")), before)

    @patch("installation_plan.verify_package")
    def test_file_at_ancestor_refused_before_any_preparation(self, _):
        self.provision_secret()
        (self.root / "file").touch()
        self.document["paths"]["logs"] = "file/nested/logs"
        self.save()
        with self.assertRaisesRegex(ValueError, "ancetre"):
            self.prepare(create=True)
        self.assertFalse((self.root / "data").exists())

    @patch("installation_plan.verify_package")
    def test_package_destination_collision_refused(self, _):
        self.provision_secret()
        self.document["paths"]["logs"] = "package/logs"
        self.save()
        with self.assertRaisesRegex(ValueError, "collision"):
            self.prepare(create=True)
        self.assertFalse((self.root / "data").exists())

    @patch("installation_plan.verify_package")
    def test_denied_write_precedes_creation_of_any_destination(self, _):
        self.provision_secret()
        with (
            patch(
                "installation_plan.Path.mkdir",
                side_effect=PermissionError,
            ),
            self.assertRaisesRegex(ValueError, "droits"),
        ):
            self.prepare(create=True)
        self.assertFalse((self.root / "data").exists())
