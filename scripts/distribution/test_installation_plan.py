"""Installation preparation leaves the supplied paths and files untouched."""

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from installation_plan import plan
from package_common import ROOT


class InstallationPlanTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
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

    def prepare(self):
        return plan(self.root / "package", "a" * 64, "b" * 40, self.config)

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
