"""Authenticated HTTPS instrument bank using the candidate's real WSGI application."""

import json
import os
import ssl
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path
from socketserver import ThreadingMixIn
from types import SimpleNamespace
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

import campaign
import pytest
from drain import call_key
from http_client import Session
from inputs import Refusal, digest, load_permit, read_json
from metrics import Evidence
from peers import emit
from test_instruments import dump
from test_peers import BACKEND, DEPENDENCIES, bank  # noqa: F401


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *_):
        return


class Threaded(ThreadingMixIn, WSGIServer):
    daemon_threads = True


def serve(root):
    sys.path.insert(0, str(BACKEND))
    config = root / "instance.json"
    os.environ["ASSESS_CONFIG_FILE"] = str(config)
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings_production"
    with make_server("127.0.0.1", 0, None, Threaded, QuietHandler) as server:
        origin = f"https://assess.example:{server.server_port}"
        document = read_json(config)
        document["http"]["origin"] = origin
        dump(config, document)
        marker = root / "permit.json"
        document = read_json(marker)
        document["origin"] = origin
        dump(marker, document)
        from config.wsgi import application

        def secure(environ, start_response):
            environ["wsgi.url_scheme"] = "https"
            return application(environ, start_response)

        server.set_app(secure)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(root / "bank.crt", root / "bank.key")
        server.socket = context.wrap_socket(server.socket, server_side=True)
        dump(root / "server-ready.json", {"pid": os.getpid()})
        server.serve_forever()


def bank_observer(channel, permit, ca_file, pids, tasks):
    del pids, tasks
    emit(channel, "ready")
    status, body, _ = Session(permit, ca_file).request("GET", "/api/health/")
    emit(channel, "observation", health=status == 200 and body["database"] == "ok")
    if channel.poll(60) and channel.recv() == "final":
        status, body, _ = Session(permit, ca_file).request("GET", "/api/health/")
        emit(
            channel,
            "end_observation",
            health=status == 200 and body["database"] == "ok",
        )


@pytest.mark.parametrize("level", [1, 2])
def test_https_sessions_metrics_and_final_scores(bank, monkeypatch, level):  # noqa: F811
    cert = bank.root / "bank.crt"
    subprocess.run(
        ["node", str(Path(__file__).with_name("test_bank_tls.mjs")), str(bank.root)],
        check=True,
    )
    with subprocess.Popen(
        [sys.executable, "-B", str(Path(__file__)), str(bank.root)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
    ) as server:
        try:
            deadline = time.monotonic() + 20
            while not (bank.root / "server-ready.json").exists():
                assert server.poll() is None and time.monotonic() < deadline
                time.sleep(0.05)
            marker = bank.root / "permit.json"
            permit = load_permit(marker, digest(marker))
            wrong_name = replace(
                permit, origin=permit.origin.replace("assess.example", "wrong.test")
            )
            with pytest.raises(ssl.SSLCertVerificationError):
                Session(wrong_name, cert).request("GET", "/api/health/")
            plan = bank.root / "charge.json"
            args = SimpleNamespace(
                level=level,
                series=1,
                rep_ref=False,
                backend=BACKEND,
                dependencies=DEPENDENCIES,
                plan=plan,
            )
            monkeypatch.setattr(campaign, "observer", bank_observer)
            with Evidence(permit, "https") as evidence:
                try:
                    campaign.execute(
                        args,
                        permit,
                        "d" * 40,
                        evidence,
                        read_json(plan),
                        durations=(1, 4, 3),
                    )
                except Refusal as reason:
                    assert level == 2 and str(reason) == "NOMINAL_BUSY"
                    stats = read_json(evidence.path / "summary.json")
                    assert stats["failure"] == "NOMINAL_BUSY"
                    assert '"outcome": "busy"' in (
                        evidence.path / "events.jsonl"
                    ).read_text(encoding="utf-8")
                else:
                    stats = read_json(evidence.path / "summary.json")
                    assert stats["counts"]["success"] >= 10 and stats["mutations"] >= 2
                    assert set(read_json(evidence.path / "scores.json")) == {
                        f"c{index}" for index in range(1, level + 1)
                    }
            raw = (evidence.path / "events.jsonl").read_text(encoding="utf-8")
            assert "password" not in raw
            started = [
                call_key(row)
                for row in map(json.loads, raw.splitlines())
                if row["event"] == "start"
            ]
            calls = read_json(evidence.path / "calls.json")
            assert sorted(started) == sorted(map(call_key, calls))
            assert (
                len(set(started))
                == len(calls)
                == stats["calls_started"]
                == stats["calls_disposed"]
            )
            assert read_json(evidence.path / "after.json")["ok"]
        finally:
            server.terminate()
            server.wait(timeout=10)


if __name__ == "__main__":
    serve(Path(sys.argv[1]))
