"""Additional isolated bank receipts for the reusable inspection, SMTP and O07."""

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from socketserver import StreamRequestHandler, TCPServer
from types import SimpleNamespace

import pytest
from backup_handoff import finish_backup, start_backup
from inputs import digest, read_json
from metrics import Evidence
from observe import windows_status
from scenarios import execute
from test_instruments import dump
from test_peers import BACKEND, DEPENDENCIES, bank  # noqa: F401


def child(permit, instruction):
    script = (
        "import sys, os; sys.path[:0] = sys.argv[1:3]; "
        "os.environ['ASSESS_CONFIG_FILE'] = sys.argv[3]; "
        "os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings_production'; "
        + instruction
    )
    return subprocess.check_output(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            script,
            str(BACKEND),
            str(Path(__file__).parent),
            str(permit.configuration),
        ],
        text=True,
        timeout=60,
    )


def test_two_real_django_openings_and_windows_counters(bank):  # noqa: F811
    code = (
        "import json; from pathlib import Path; from inputs import digest, load_permit; "
        "from inspect_db import django_settings; p = Path(sys.argv[3]).with_name('permit.json'); "
        "print(json.dumps(django_settings(load_permit(p, digest(p)), Path(sys.argv[1]), "
        f"Path({str(DEPENDENCIES)!r}))))"
    )
    result = json.loads(child(bank, code))
    assert result["ok"] and len(result["openings"]) == 2
    assert all(item["busy_timeout"] == 5000 for item in result["openings"])
    metrics = windows_status([os.getpid()], [])
    assert metrics["free_memory_bytes"] > 0 and 0 <= metrics["cpu_percent"] <= 100
    assert metrics["processes"][0]["pid"] == os.getpid()


class SMTP(StreamRequestHandler):
    def reply(self, line):
        self.wfile.write(line + b"\r\n")

    def handle(self):
        self.reply(b"220 loopback-bank")
        for line in self.rfile:
            verb = line.split(b" ", 1)[0].strip().upper()
            if verb == b"DATA":
                self.reply(b"354 Send message")
                for data in self.rfile:
                    if data == b".\r\n":
                        self.server.accepted += 1
                        self.reply(b"250 Accepted")
                        break
            elif verb == b"QUIT":
                self.reply(b"221 Closing")
                return
            else:
                self.reply(b"250 OK")


@pytest.mark.parametrize("case", ["smtp_busy", "password_writer_release"])
def test_actual_smtp_acceptance_and_recovery(bank, case):  # noqa: F811
    args = SimpleNamespace(case=case, backend=BACKEND, dependencies=DEPENDENCIES)
    with TCPServer(("127.0.0.1", 0), SMTP) as server:
        server.accepted = 0
        document = read_json(bank.configuration)
        document["smtp"].update(
            host="127.0.0.1", port=server.server_address[1], starttls=False
        )
        dump(bank.configuration, document)
        plan = read_json(bank.root / "plan.json")
        if case == "smtp_busy":
            job = child(
                bank,
                "from config.wsgi import application; "
                "from notifications.queue import enqueue_email; "
                "print(enqueue_email(recipient='fictif@example.test', subject='Fictif', "
                "body='Fictif', organization_id=1).pk)",
            ).strip()
            plan["first"]["email_job"] = job
        else:
            job = child(
                bank,
                "from config.wsgi import application; "
                "from identities.models import User; from identities.password_models import "
                "PasswordResetDelivery; "
                "User.objects.filter(username='Fictitious-bank-coach')"
                ".update(email='fictif@example.test'); "
                "print(PasswordResetDelivery.objects.create(email='fictif@example.test').pk)",
            )
            plan["first"]["password_job"] = int(job.strip())
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            with Evidence(bank, "smtp") as evidence:
                execute(args, bank, "d" * 40, evidence, plan)
            assert server.accepted == 1
        finally:
            server.shutdown()
            thread.join(timeout=10)
    events = (evidence.path / "events.jsonl").read_text(encoding="utf-8")
    assert events.count('"event": "smtp_accepted"') == 1
    result = read_json(evidence.path / "results.json")
    if case == "smtp_busy":
        assert result["busy"]
    else:
        assert result["value"] == "sent" and "retry_after_rollback" in events


def test_rep_ref_handoff_reuses_o07_closed_files(bank):  # noqa: F811
    document = read_json(bank.configuration)
    for value in document["paths"].values():
        Path(value).mkdir(parents=True, exist_ok=True)
    for key in ("frontend", "static", "runtime"):
        (Path(document["paths"][key]) / "index.html").write_text(
            "Bank asset", encoding="utf-8"
        )
    for key in ("certificate_file", "private_key_file"):
        path = bank.root / f"bank-{key}.txt"
        path.write_text("Fictitious bench input", encoding="utf-8")
        document["http"][key] = str(path)
    dump(bank.configuration, document)
    args = SimpleNamespace(backend=BACKEND, dependencies=DEPENDENCIES)
    with Evidence(bank, "o07") as evidence:
        process = start_backup(args, bank, evidence, time.monotonic() - 60)
        try:
            assert process.wait(timeout=120) == 0, (
                evidence.path / "o07.stderr"
            ).read_bytes()
        finally:
            finish_backup(process, evidence)
    assert (evidence.path / "o07.txt").read_text().startswith("VERIFIED ")
    backups = list(Path(document["paths"]["backups"]).glob("*/manifest.json"))
    assert (
        len(backups) == 1
        and digest(backups[0]) in (evidence.path / "o07.txt").read_text()
    )


@pytest.mark.parametrize("case", ["double_copy", "double_finalize"])
def test_two_authenticated_peers_preserve_critical_effects(bank, case):  # noqa: F811
    plan = read_json(bank.root / "plan.json")
    run = plan["first"]["run"]
    operation = (
        "import json, secrets; from config.wsgi import application; "
        "from identities.models import User; from assessments.models import EvaluationRun; "
        "from pathlib import Path; "
        "private_value = secrets.token_urlsafe(24); "
        "actor = User.objects.create_superuser(username='synthetic-observer', password=private_value); "
        "Path(sys.argv[3]).with_name('second.json').write_text(json.dumps("
        "{'username': actor.username, 'password': private_value}), encoding='utf-8'); "
        f"EvaluationRun.objects.get(pk={run}).questions.filter(index=2).update(score=5); "
        "print(actor.pk)"
    )
    actor_id = int(child(bank, operation).strip())
    plan["actors"].append({"id": actor_id, "credentials": "second.json"})
    args = SimpleNamespace(case=case, backend=BACKEND, dependencies=DEPENDENCIES)
    with Evidence(bank, case) as evidence:
        execute(args, bank, "d" * 40, evidence, plan)
    results = read_json(evidence.path / "results.json")
    assert [row["status"] for row in results] == (
        [201, 201] if case == "double_copy" else [200, 500, 200, 200]
    )
