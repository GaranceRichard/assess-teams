"""NC03: parser errors never disclose operator-supplied argument values."""

import pytest

from tools.sqlite_backup import main

MARKER = "FICTIONAL_PRIVATE_ARGUMENT"

pytestmark = pytest.mark.functional


@pytest.mark.parametrize(
    "arguments",
    [
        ["create", "--config", "fixture.json", "--timeout", MARKER],
        ["create", "--config", "fixture.json", "--unknown", MARKER],
        ["verify", MARKER, "--expected-manifest-sha256"],
        [MARKER],
    ],
)
def test_cli_parser_refuses_without_echoing_arguments(arguments, capsys):
    with pytest.raises(SystemExit) as refused:
        main(arguments)

    output = capsys.readouterr()
    assert refused.value.code == 2
    assert output.out == ""
    assert output.err == "REFUSED INVALID_ARGUMENTS\n"


@pytest.mark.parametrize("command", [[], ["create"], ["verify"]])
def test_cli_help_remains_available(command, capsys):
    with pytest.raises(SystemExit) as help_result:
        main([*command, "--help"])

    output = capsys.readouterr()
    assert help_result.value.code == 0
    assert output.err == ""
    assert output.out.startswith("usage:")
