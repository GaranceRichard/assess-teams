"""Run a maintenance entry point after the Windows verifier admits the runtime."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parent
PACKAGE = TOOLS.parents[1]
RUN_TOOL = """
import runpy, sys
sys.path[:0] = sys.argv[1:4]
sys.argv = sys.argv[4:]
runpy.run_module(sys.argv[0], run_name="__main__")
"""


def run(command, arguments):
    sys.path.insert(0, str(TOOLS))
    from package_tooling import COMMANDS, verified_pip

    if command not in COMMANDS:
        raise ValueError("Unknown package tool")
    pip = verified_pip(PACKAGE)
    sys.path.insert(0, str(pip))
    from python_wheelhouse import install_verified_wheels, verify

    wheelhouse = PACKAGE / "python"
    locked = verify(wheelhouse, quiet=True)
    python = Path(sys.executable)
    with TemporaryDirectory(prefix="assess-tool-") as temporary:
        dependencies = Path(temporary) / "site-packages"
        install_verified_wheels(wheelhouse, python, dependencies, locked, quiet=True)
        # On Windows the child must exit before the native wheels can be removed.
        return subprocess.run(
            [
                str(python),
                "-I",
                "-S",
                "-B",
                "-c",
                RUN_TOOL,
                str(TOOLS),
                str(dependencies),
                str(pip),
                COMMANDS[command],
                *arguments,
            ],
            check=False,
            cwd=python.parent,
        ).returncode


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv[1], sys.argv[2:]))
    except (OSError, ValueError, subprocess.SubprocessError):
        sys.exit("REFUS MEP-024: outillage local incomplet ou amorcage refuse")
