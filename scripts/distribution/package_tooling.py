"""Immutable inputs of the REF-WIN-01 target maintenance tools."""

from package_common import digest, require

PIP_WHEEL = "distribution/tooling/pip-26.3-py3-none-any.whl"
PIP_SHA256 = "f3b60b20ffaadd4415ed7957212a38ac63fa4c5fa375bd0f4a797777940fad13"
LAUNCHER = "scripts/distribution/invoke-package.ps1"
COMMANDS = {
    "plan": "installation_plan",
    "install": "installation_components",
    "initialize": "installation_database",
    "diagnose": "installation_diagnostic",
    "cycle": "installation_cycle",
    "upgrade": "installation_upgrade",
    "rollback": "installation_rollback",
}
ROLLBACK_SOURCES = {
    f"scripts/distribution/{module}.py"
    for module in (
        "installation_rollback",
        "rollback_history",
        "rollback_operation",
        "rollback_snapshot",
    )
}
TOOL_SOURCES = {
    *ROLLBACK_SOURCES,
    LAUNCHER,
    PIP_WHEEL,
    *(
        f"scripts/distribution/{name}.py"
        for name in (
            *COMMANDS.values(),
            "cycle_controller",
            "cycle_plan",
            "cycle_windows",
            "diagnostic_http",
            "diagnostic_runtime",
            "initial_superadmin",
            "initialize_sqlite",
            "installation_release",
            "offline_pip",
            "package_common",
            "package_tool",
            "package_tooling",
            "probe_installed",
            "python_wheelhouse",
            "upgrade_assets",
            "upgrade_backup",
            "upgrade_release",
            "wheel_metadata",
        )
    ),
    "scripts/distribution/installation_restore.py",
    "scripts/distribution/restore_selection.py",
    "scripts/distribution/restore-shared-runtime.ps1",
    "scripts/distribution/restore_runtime_guard.ps1",
    "scripts/distribution/restore_runtime_handles.ps1",
    "scripts/distribution/cycle_scheduler.ps1",
    "scripts/distribution/upgrade_scheduler.ps1",
}


def verified_pip(root):
    wheel = root / PIP_WHEEL
    require(digest(wheel.read_bytes()) == PIP_SHA256, "Tooling pip wheel hash mismatch")
    return wheel


def tooling_contract(root):
    verified_pip(root)
    return {
        "launcher": LAUNCHER,
        "pipWheel": PIP_WHEEL,
        "pipSha256": PIP_SHA256,
        "pipOrigin": "https://pypi.org/project/pip/26.3/#files",
    }
