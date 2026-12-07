import json
from types import SimpleNamespace

import pytest

from tests.distribution_database_helpers import installation_fixture  # noqa: F401


@pytest.fixture
def orchestration(tmp_path, monkeypatch, installation):
    import installation_upgrade as tool

    database = installation.database
    database.write_bytes(b"persistent sqlite fixture")
    paths = installation.document["paths"]
    state = tmp_path / "ops"
    state.mkdir()
    (state / "cycle.json").write_text("{}", encoding="utf-8")
    old = {"identity": {"manifestSha256": "a" * 64, "sourceCommit": "a" * 40}}
    new = {"identity": {"manifestSha256": "b" * 64, "sourceCommit": "b" * 40}}
    args = SimpleNamespace(state=state, wait=2, ca_file=None, required_file=[])
    report = {"status": "failed"}
    calls = []
    backup = {"id": "tested-receipt", "manifestSha256": "c" * 64}
    snapshot = paths["backups"] / "verified.sqlite3"
    scheduler = SimpleNamespace(call=lambda action, **options: calls.append(action))
    monkeypatch.setattr(tool, "Scheduler", lambda _: scheduler)
    for name, result in (
        ("capture", backup),
        ("verify", snapshot),
        ("check_release", None),
        ("activate_assets", None),
        ("verify_control", installation.config),
    ):

        def operation(*_, name=name, result=result):
            calls.append(name)
            return result

        monkeypatch.setattr(tool, name, operation)

    class Control:
        def __init__(self, state, plan, scheduler, wait, ca):
            self.plan = plan

        def stop(self, report):
            calls.append("stop")

        def status(self, report):
            calls.append("stopped")
            return "stopped"

        def start(self, diagnosis, report):
            calls.append("start")
            assert self.plan == new
            assert json.loads((state / "cycle.json").read_text()) == new
            report["diagnostic"] = diagnosis()
            return "running"

    def diagnose(report, config, document, identity, ca):
        calls.append("diagnose")
        assert identity == new["identity"]
        return {"status": "passed"}

    monkeypatch.setattr(tool, "Controller", Control)
    monkeypatch.setattr(tool, "diagnose_prepared", diagnose)
    monkeypatch.setattr(
        tool, "migrate", lambda *_, snapshot=None: calls.append("plan" if snapshot else "migrate")
    )
    return SimpleNamespace(
        tool=tool,
        args=args,
        state=state,
        report=report,
        calls=calls,
        apply=lambda: tool.apply(
            args,
            report,
            old,
            new,
            installation.document,
            paths["releases"] / "old",
            paths["releases"] / "new",
            installation.config,
            (),
        ),
    )


def test_verify_before_migration_and_diagnose_updated_release(orchestration):
    context = orchestration
    context.apply()
    assert context.calls == [
        "stop",
        "capture",
        "verify",
        "check_release",
        "plan",
        "verify_control",
        "stopped",
        "migrate",
        "activate_assets",
        "verify_control",
        "rebind",
        "start",
        "diagnose",
    ]
    assert context.report["status"] == "updated"
    assert context.report["diagnostic"]["status"] == "passed"
    assert not (context.state / "upgrade.pending").exists()
    (journal,) = context.state.glob("upgrade-*.jsonl")
    assert "backup-verification" in journal.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("fault", "stage"), [("verify", "backup-verification"), ("migrate", "migration")]
)
def test_refusal_after_drain_blocks_start_and_keeps_previous_plan(
    orchestration, monkeypatch, fault, stage
):
    context = orchestration

    def refuse(*_, snapshot=None):
        if fault == "verify" or snapshot is None:
            raise ValueError("refused")

    monkeypatch.setattr(context.tool, fault, refuse)
    with pytest.raises(ValueError, match="refused"):
        context.apply()
    assert context.report["stage"] == stage
    assert context.report["status"] == "failed"
    assert context.calls[0] == "stop"
    assert not {"start", "rebind", "activate_assets"} & set(context.calls)
    assert json.loads((context.state / "cycle.json").read_text()) == {}
    assert (context.state / "upgrade.pending").is_file()

    from installation_cycle import operate

    with pytest.raises(context.tool.CycleError, match="upgrade-maintenance"):
        operate(SimpleNamespace(state=context.state, operation="start"), {})


def test_invalid_package_is_refused_before_maintenance(orchestration, monkeypatch):
    context = orchestration
    args = context.args
    args.runtime_admission = context.state / "admission.json"
    old = {"identity": {}}
    monkeypatch.setattr(context.tool, "read_plan", lambda _: old)
    monkeypatch.setattr(context.tool, "identity_for", lambda *_: {})
    monkeypatch.setattr(
        context.tool,
        "validate_installation",
        lambda *_: (
            {"paths": {"frontend": args.state / "web", "static": args.state / "static"}},
            None,
        ),
    )
    config = context.state / "config.json"
    monkeypatch.setattr(context.tool, "verify_control", lambda *_: config)

    def refuse(*_):
        raise ValueError("format applicatif requis")

    monkeypatch.setattr(context.tool, "stage_release", refuse)
    with pytest.raises(ValueError, match="format applicatif requis"):
        context.tool.upgrade(args, context.report)
    assert not (context.state / "upgrade.pending").exists()
    assert context.calls == []


def test_assets_preserve_unmanaged_static_and_refuse_colliding_file(installation, tmp_path):
    from upgrade_assets import activate_assets

    def content(root, files):
        root.mkdir()
        for name, value in files.items():
            (root / name).write_text(value, encoding="utf-8")

    previous, candidate, actual = (tmp_path / name for name in ("old", "next", "live"))
    content(previous, {"owned.txt": "old", "obsolete.txt": "stale"})
    content(candidate, {"owned.txt": "upgrade", "new.txt": "candidate"})
    content(actual, {"owned.txt": "old", "obsolete.txt": "stale", "custom.txt": "keep"})
    (actual / "new.txt").write_text("unmanaged", encoding="utf-8")
    with pytest.raises(ValueError, match="asset-collision"):
        activate_assets([(previous, candidate, actual, False)])
    assert (actual / "new.txt").read_text() == "unmanaged"
    assert (actual / "owned.txt").read_text() == "old"
    (actual / "new.txt").unlink()
    activate_assets([(previous, candidate, actual, False)])
    assert (actual / "owned.txt").read_text() == "upgrade"
    assert (actual / "new.txt").read_text() == "candidate"
    assert (actual / "custom.txt").read_text() == "keep"
    assert not (actual / "obsolete.txt").exists()
