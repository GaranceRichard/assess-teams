"""Regression tests for the isolated instruments. No application configuration required."""

import hashlib
import io
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import boite
import negatifs
import relais
import verrou

RECIPIENT = "lot7@example.test"
JOB = "password-7"
DATA = (
    b"To: lot7@example.test\r\nMessage-ID: <password-7@assess-teams.local>\r\n\r\nprivate-body\r\n"
)


class Dialogue:
    def __init__(self):
        self.input = io.BytesIO(
            b"EHLO client\r\nMAIL FROM:<unit@example.test>\r\nRCPT TO:<lot7@example.test>\r\n"
            b"DATA\r\n" + DATA + b".\r\nQUIT\r\n"
        )
        self.output = io.BytesIO()
        self.readline = self.input.readline
        self.write = self.output.write
        self.flush = self.output.flush


class SMTPTests(unittest.TestCase):
    def test_receipt_requires_exact_message_and_recipient(self):
        boite.receive(DATA, RECIPIENT, JOB)
        for invalid in (
            DATA.replace(b"password-7", b"password-8"),
            DATA.replace(b"lot7", b"other"),
            DATA.split(b"private-body")[0],
            b"Message-ID: <password-7@assess-teams.local>\r\n" + DATA,
        ):
            with self.assertRaises(ValueError):
                boite.receive(invalid, RECIPIENT, JOB)

    def test_dispositions_and_redaction(self):
        for card, outcome in (
            ("ok", "acknowledged"),
            ("lost", "received"),
            ("blind", "observation_unavailable"),
            ("drop", "rejected"),
            ("450", "refused"),
            ("550", "refused"),
        ):
            with self.subTest(card=card), redirect_stdout(io.StringIO()) as log:
                dialogue = Dialogue()
                relais.session(dialogue, card, RECIPIENT, JOB)
                evidence = log.getvalue()
                self.assertIn(outcome, evidence)
                self.assertEqual("accepted" in evidence, card in ("ok", "lost"))
                self.assertEqual(b"250 queued" in dialogue.output.getvalue(), card == "ok")
                for value in (JOB, RECIPIENT, "private-body"):
                    self.assertNotIn(value, evidence)

    def test_wrong_envelope_or_id_cannot_pass(self):
        with redirect_stdout(io.StringIO()) as log:
            for address, job in (("other@example.test", JOB), (RECIPIENT, "password-8")):
                with self.assertRaises(ValueError):
                    relais.session(Dialogue(), "ok", address, job)
            self.assertNotIn("accepted", log.getvalue())


class SQLiteTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name).resolve() / "clone.sqlite3"
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                CREATE TABLE identities_organization(id INTEGER PRIMARY KEY);
                CREATE TABLE journals_logentry(
                    id INTEGER PRIMARY KEY,
                    organization_id INTEGER REFERENCES identities_organization(id)
                    DEFERRABLE INITIALLY DEFERRED
                );
                INSERT INTO journals_logentry(id) VALUES (1),(2),(3),(4),(5);
            """)
        self.digest = hashlib.sha256(self.path.read_bytes()).hexdigest()

    def test_reservation_and_release_on_interrupt(self):
        def interrupt(seconds):
            with closing(sqlite3.connect(self.path, timeout=0)) as other:
                with self.assertRaises(sqlite3.OperationalError) as error:
                    other.execute("BEGIN IMMEDIATE")
                self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY)
            raise KeyboardInterrupt

        with patch.object(verrou.time, "sleep", interrupt), self.assertRaises(KeyboardInterrupt):
            verrou.hold(self.path, self.digest, 1)
        with closing(sqlite3.connect(self.path, timeout=0)) as db:
            db.execute("BEGIN IMMEDIATE")
            db.rollback()
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).hexdigest(), self.digest)

    def test_wrong_anchor_or_duration(self):
        for digest, seconds in (("bad", 1), (self.digest, 31), (self.digest, 0)):
            with self.assertRaises(ValueError):
                verrou.hold(self.path, digest, seconds)

    def test_initial_vs_final_integrity_and_rollback(self):
        for phase in ("initial", "final"):
            copy = self.path.with_name(phase)
            negatifs.prepare(self.path, self.digest, copy, phase)
            with self.assertRaises(FileExistsError):
                negatifs.prepare(self.path, self.digest, copy, phase)
            with closing(sqlite3.connect(copy)) as db:
                db.execute("PRAGMA foreign_keys=ON")
                check = "PRAGMA foreign_key_check"
                self.assertEqual(len(db.execute(check).fetchall()), int(phase == "initial"))
                if phase == "final":
                    db.execute("DELETE FROM journals_logentry WHERE id=2")
                    self.assertEqual(len(db.execute(check).fetchall()), 1)
                    db.rollback()
                    self.assertEqual(db.execute(check).fetchall(), [])
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).hexdigest(), self.digest)
