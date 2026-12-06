from datetime import UTC, datetime

import pytest

from tests.distribution_database_helpers import installation_fixture  # noqa: F401


@pytest.fixture
def prepared(installation, monkeypatch):
    import cycle_plan

    monkeypatch.setattr(cycle_plan, "check_timezone", lambda *_: None)
    document = installation.document
    document["http"]["proxies"] = ["127.0.0.1"]
    document["paths"]["frontend"] = installation.private / "frontend"
    document["paths"]["static"] = installation.private / "static"
    state = installation.private / "cycle"
    release = installation.private / "installed"
    for name in ("scripts/operations/run_component.py", "hosting/caddy/caddy.exe"):
        path = release / "package" / name
        path.parent.mkdir(parents=True)
        path.touch()
    return cycle_plan, document, installation.config, release, state


def test_plan_uses_distinct_windows_actions_and_offline_tls(prepared, monkeypatch):
    module, document, config, release, state = prepared
    monkeypatch.setattr(module.os, "fsencode", lambda _: b"short-socket-path")
    plan, caddy = module.make_plan(
        document, config, release, {}, state, "bench-frontend", datetime(2026, 1, 2, tzinfo=UTC)
    )
    tasks = plan["tasks"]
    assert tasks["frontend"]["account"] != tasks["api"]["account"]
    assert tasks["api"]["executable"].endswith("python.exe")
    assert tasks["frontend"]["executable"].endswith("caddy.exe")
    assert tasks["notifications"]["interval"] == "PT60S"
    assert tasks["password-resets"]["boundary"] == "2026-01-02T00:01:00Z"
    assert tasks["due"]["boundary"].endswith("T02:00:00")
    assert caddy["admin"]["listen"].startswith("unix/")
    assert caddy["apps"]["http"]["servers"]["mess"]["automatic_https"]["disable"]


@pytest.mark.parametrize(
    ("invalid", "reason"),
    [
        ("identity", "frontend-identity"),
        ("directory", "control-path-overlap"),
        ("proxy", "proxy-pair"),
        ("interval", "scheduler-interval"),
    ],
)
def test_plan_refuses_profile_drift(prepared, invalid, reason):
    module, document, config, release, state = prepared
    account = "bench-frontend"
    if invalid == "identity":
        account = document["services"]["account"]
    if invalid == "directory":
        state = document["paths"]["tmp"]
    if invalid == "proxy":
        document["http"]["proxies"] = ["192.0.2.3"]
    if invalid == "interval":
        document["services"]["delivery_seconds"] = 59
    with pytest.raises(ValueError, match=reason):
        module.make_plan(document, config, release, {}, state, account, datetime.now(UTC))
