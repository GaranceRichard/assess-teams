import json
import time
from contextlib import nullcontext
from types import SimpleNamespace
from uuid import uuid4

import pytest

from tests.distribution_database_helpers import installation_fixture  # noqa: F401

pytestmark = pytest.mark.functional


@pytest.fixture
def rollback_case(installation, tmp_path, monkeypatch):
    import rollback_operation as tool
    from package_common import digest
    from rollback_history import UPGRADE_STAGES

    def identity(value):
        return {
            "sourceCommit": value * 40,
            "manifestSha256": value * 64,
            "runtimeAdmissionSha256": "d" * 64,
        }

    old, new = identity("a"), identity("b")
    state, clone_state = tmp_path / "s", tmp_path / "c"
    state.mkdir()
    clone_state.mkdir()
    clone_config = tmp_path / "isolated.json"
    clone_config.write_text("{}", encoding="utf-8")
    config = installation.config
    (state / "cycle.json").write_text(json.dumps({"identity": new}), encoding="utf-8")
    point = str(uuid4())
    backup = {"id": point, "manifestSha256": "c" * 64}
    history = state / ("upgrade-" + uuid4().hex + ".jsonl")
    records = [dict(stage=stage) for stage in UPGRADE_STAGES]
    records[0].update({"from": old, "to": new})
    records[2]["backup"] = backup
    records[-1].update({"from": old, "to": new})
    history.write_text("\n".join(map(json.dumps, records)), encoding="utf-8")
    args = SimpleNamespace(
        state=state,
        clone_state=clone_state,
        configuration=clone_config,
        upgrade_trace=history.name,
        upgrade_sha256=digest(history.read_bytes()),
        point=point,
        backup_sha256=backup["manifestSha256"],
        required_file=[],
        runtime_admission=tmp_path / "admission.json",
        authorization="test",
        wait=2,
        ca_file=None,
        frontend_account="fixture-frontend",
    )
    source = installation.document
    clone_database = tmp_path / "clone.sqlite3"
    clone = {
        **source,
        "paths": {
            key: path if key == "runtime" else tmp_path / "clone" / key
            for key, path in source["paths"].items()
        },
        "sqlite": {"file": clone_database},
        "secrets": {"django_key_file": tmp_path / "clone.key"},
        "http": {
            **source["http"],
            "certificate_file": tmp_path / "clone.crt",
            "private_key_file": tmp_path / "clone.tls",
        },
    }
    calls = []

    def prepare(options):
        calls.append("prepare")
        data = {"identity": old, "configurationSha256": tool.digest(clone_config)}
        (options.state / "cycle.json").write_text(json.dumps(data), encoding="utf-8")

    def recover(*_):
        calls.append("restore")
        clone_database.write_bytes(b"verified SQLite fixture")
        return {
            "status": "restored",
            "backup_id": point,
            "database_sha256": tool.digest(clone_database),
        }

    def diagnosis(*_):
        calls.append("diagnose")
        return {"status": "passed"}

    class Control:
        def __init__(self, control, plan, *_):
            self.control = control
            assert plan["identity"] == (new if control == state else old)

        def stop(self, _report):
            assert (self.control / "upgrade.pending").exists()
            calls.append("stop-source" if self.control == state else "stop-clone")
            return "stopped"

        def start(self, diagnostic, report, *, services_only=False):
            assert services_only
            assert (self.control / "upgrade.pending").exists()
            calls.append("start")
            report.update(diagnostic=diagnostic(), components={})
            if report["diagnostic"]["status"] != "passed":
                raise tool.CycleError("diagnostic")
            return "running-with-workers-suspended"

    monkeypatch.setattr(tool, "operation_lock", lambda _: nullcontext())
    monkeypatch.setattr(
        tool,
        "read_plan",
        lambda control: json.loads((control / "cycle.json").read_text(encoding="utf-8")),
    )
    monkeypatch.setattr(
        tool, "verify_control", lambda control, _: config if control == state else clone_config
    )
    monkeypatch.setattr(
        tool, "prepared_configuration", lambda path: source if path == config else clone
    )
    monkeypatch.setattr(tool, "check_components", lambda *_: None)
    monkeypatch.setattr(tool, "verify_package", lambda *_, **__: None)
    monkeypatch.setattr(tool, "recover_snapshot", recover)
    monkeypatch.setattr(tool, "prepare", prepare)
    monkeypatch.setattr(tool, "Controller", Control)
    monkeypatch.setattr(tool, "Scheduler", lambda _: SimpleNamespace(call=calls.append))
    monkeypatch.setattr(tool, "diagnose_prepared", diagnosis)
    report = {"status": "failed"}
    return SimpleNamespace(
        run=lambda: tool.rollback(args, report, time.monotonic()),
        tool=tool,
        report=report,
        calls=calls,
        history=history,
        args=args,
        clone=clone,
    )


def test_recovers_services_only_after_verifying_point_and_draining_source(rollback_case):
    case = rollback_case
    trace = case.history.read_bytes()
    case.run()
    assert case.calls == ["restore", "prepare", "register", "stop-source", "start", "diagnose"]
    assert case.report["status"] == "recovered-services-only"
    assert (case.args.state / "upgrade.pending").exists()
    evidence = (case.args.clone_state / case.report["journal"]).read_text(encoding="utf-8")
    journal = [json.loads(line) for line in evidence.splitlines()]
    assert journal[0]["point"] == case.args.point
    assert journal[-1]["stage"] == "completed"
    assert journal[-1]["elapsedMilliseconds"] >= journal[0]["elapsedMilliseconds"]
    assert case.history.read_bytes() == trace


@pytest.mark.parametrize("scenario", ["missing", "altered", "unrelated", "overlap"])
def test_refuses_before_touching_source_or_restoring_clone(rollback_case, scenario):
    case = rollback_case
    if scenario == "missing":
        case.history.unlink()
    elif scenario == "altered":
        case.history.write_text("altered", encoding="utf-8")
    elif scenario == "unrelated":
        case.args.point = str(uuid4())
    else:
        case.clone["paths"]["data"] = case.args.state / "same-data"
    with pytest.raises(case.tool.CycleError):
        case.run()
    assert case.calls == []
    assert not (case.args.state / "upgrade.pending").exists()
    assert not (case.args.clone_state / "upgrade.pending").exists()


def test_unproven_start_drains_clone_and_keeps_both_fences(rollback_case, monkeypatch):
    case = rollback_case
    monkeypatch.setattr(case.tool, "diagnose_prepared", lambda *_: {"status": "failed"})
    with pytest.raises(case.tool.CycleError, match="diagnostic"):
        case.run()
    assert case.calls[-3:] == ["stop-source", "start", "stop-clone"]
    assert case.report["status"] == "failed"
    assert case.report["stage"] == "start-clone"
    assert case.report["cleanup"] == "stopped"
    assert all(
        (control / "upgrade.pending").exists()
        for control in (case.args.state, case.args.clone_state)
    )
