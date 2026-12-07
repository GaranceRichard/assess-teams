import copy
from datetime import UTC, datetime, timedelta

import pytest

from tests.distribution_database_helpers import installation_fixture  # noqa: F401


@pytest.fixture
def cycle(installation, monkeypatch):
    import cycle_controller as module

    class Scheduler:
        def __init__(self):
            self.actions = []
            self.tasks = {
                name: {"active": 0, "enabled": False, "lastRun": None, "nextRun": None, "code": 0}
                for name in module.COMPONENTS
            }
            self.fail = None
            self.hold = None

        def call(self, action, name=None):
            if action == "snapshot":
                return copy.deepcopy(self.tasks)
            if action == "ports":
                return {"occupied": False}
            self.actions.append((action, name))
            task = self.tasks[name]
            if action == "enable":
                task.update(enabled=True, nextRun="tomorrow")
            if action == "disable":
                task.update(enabled=False, nextRun=None)
            if action == "run":
                last_run = datetime.now(UTC) + timedelta(seconds=len(self.actions))
                task.update(lastRun=last_run.isoformat(), code=int(self.fail == name))
                task["active"] = int(name in module.SERVICES and self.fail != name)

    scheduler = Scheduler()

    def close(executable, path):
        assert executable == "caddy.exe"
        assert path == "private.sock"
        assert all(not scheduler.tasks[name]["enabled"] for name in module.WORKERS)
        scheduler.tasks["frontend"]["active"] = 0
        return True

    monkeypatch.setattr(module, "close_frontend", close)
    state = installation.private.parent
    plan = {
        "apiPort": 8000,
        "frontendPort": 8443,
        "adminAddress": "private.sock",
        "tasks": {
            **{name: {"interval": "PT60S"} for name in module.DELIVERY},
            "frontend": {"executable": "caddy.exe"},
        },
    }
    control = module.Controller(state, plan, scheduler, 0.1)
    monkeypatch.setattr(module.time, "sleep", lambda _: None)
    monkeypatch.setattr(control, "probe", lambda: None)

    def sleep(pause):
        if (state / "api.stop").exists():
            assert not scheduler.tasks["frontend"]["active"]
            scheduler.tasks["api"]["active"] = 0
            if scheduler.hold is None:
                return
            scheduler.tasks[scheduler.hold]["active"] = 0

    original = control.snapshot

    def snapshot():
        sleep(0)
        return original()

    monkeypatch.setattr(control, "snapshot", snapshot)
    return control, scheduler, module


def diagnostic_pass():
    return {"status": "passed"}


def test_cycle_start_refuses_duplicate_and_restarts_after_drain(cycle):
    control, scheduler, module = cycle
    assert control.start(diagnostic_pass, {}) == "running"
    worker_starts = [(op, name) for op, name in scheduler.actions if op == "run"]
    assert worker_starts == [("run", name) for name in (*module.SERVICES, *module.DELIVERY)]
    with pytest.raises(module.CycleError, match="instance-not-stopped"):
        control.start(diagnostic_pass, {})
    scheduler.hold = "notifications"
    scheduler.tasks[scheduler.hold]["active"] = 1
    assert control.stop({}) == "stopped"
    assert not any(task["active"] or task["enabled"] for task in scheduler.tasks.values())
    assert control.start(diagnostic_pass, {}) == "running"


def test_startup_failure_and_bad_latest_worker_result_are_observable(cycle):
    control, scheduler, module = cycle
    scheduler.fail = "frontend"
    report = {}
    with pytest.raises(module.CycleError, match="service-exited"):
        control.start(diagnostic_pass, report)
    assert report["cleanup"] == "stopped"
    scheduler.fail = None
    assert control.start(diagnostic_pass, {}) == "running"
    scheduler.tasks["notifications"]["code"] = 1
    with pytest.raises(module.CycleError, match="worker-notifications"):
        control.status({})


def test_stop_refuses_when_worker_is_still_processing(cycle):
    control, scheduler, module = cycle
    assert control.start(diagnostic_pass, {}) == "running"
    scheduler.tasks["notifications"]["active"] = 1
    with pytest.raises(module.CycleError, match="process-drain"):
        control.stop({})
    assert scheduler.tasks["notifications"]["active"] == 1
    assert not control.workers.exists()
    scheduler.tasks["notifications"]["active"] = 0
    assert control.stop({}) == "stopped"


def test_stop_reports_a_failed_pass_that_was_in_flight(cycle):
    control, scheduler, module = cycle
    assert control.start(diagnostic_pass, {}) == "running"
    scheduler.hold = "notifications"
    scheduler.tasks[scheduler.hold].update(active=1, code=1)
    report = {}
    with pytest.raises(module.CycleError, match="unclean-component-exit"):
        control.stop(report)
    assert report["components"]["notifications"]["code"] == 1
    assert not any(task["active"] for task in report["components"].values())


def test_recovery_restarts_and_diagnoses_with_all_workers_suspended(cycle):
    control, scheduler, module = cycle
    for _ in range(2):
        report = {}
        assert (
            control.start(diagnostic_pass, report, services_only=True)
            == "running-with-workers-suspended"
        )
        assert report["diagnostic"] == {"status": "passed"}
        assert control.status({}, services_only=True) == "running-with-workers-suspended"
        assert not control.workers.exists()
        assert control.stop({}) == "stopped"
    assert [(op, name) for op, name in scheduler.actions if op == "run"] == [
        ("run", name) for name in (*module.SERVICES, *module.SERVICES)
    ]


def test_recovery_refuses_an_enabled_worker_or_failed_diagnostic(cycle):
    control, scheduler, module = cycle
    with pytest.raises(module.CycleError, match="diagnostic"):
        control.start(lambda: {"status": "failed"}, {}, services_only=True)
    assert control.status({}, services_only=True) == "stopped"
    control.start(diagnostic_pass, {}, services_only=True)
    scheduler.tasks["due"]["enabled"] = True
    with pytest.raises(module.CycleError, match="workers-not-suspended"):
        control.status({}, services_only=True)
