"""Shell completion, through click's bash protocol."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from padeploy import cli

FLASK = '[tool.padeploy]\nUSER = "arthur"\nREMOTE_DIR = "/home/arthur/site"\n'
DJANGO = FLASK + 'FRAMEWORK = "django"\n'
CUSTOM = FLASK + 'GROUPS = { data = { paths = ["data.db"], default = false } }\n'


def complete(line: str) -> list[str]:
    """The completions bash would offer for ``line``, as a Tab press at its end."""
    words = line.split(" ")
    result = CliRunner().invoke(
        cli.main,
        prog_name="padeploy",
        env={
            "_PADEPLOY_COMPLETE": "bash_complete",
            "COMP_WORDS": line,
            "COMP_CWORD": str(len(words) - 1),
        },
    )
    assert result.exit_code == 0, result.output
    # Each item is "type,value"; no items prints an empty line.
    return [item.split(",", 1)[1] for item in result.output.splitlines() if item]


@pytest.mark.parametrize(
    ("pyproject", "line", "expected"),
    [
        pytest.param(FLASK, "padeploy de", ["deploy"], id="command"),
        pytest.param(FLASK, "padeploy deploy --wi", ["--with"], id="option"),
        pytest.param(FLASK, "padeploy deploy --with ", ["code", "assets"], id="with-flask"),
        pytest.param(
            DJANGO, "padeploy deploy --only ", ["code", "assets", "migrations"], id="only-django"
        ),
        pytest.param(CUSTOM, "padeploy deploy --with ", ["code", "assets", "data"], id="custom"),
        pytest.param(DJANGO, "padeploy deploy --with m", ["migrations"], id="prefix"),
        pytest.param(DJANGO, "padeploy deploy --with x", [], id="no-match"),
        pytest.param(None, "padeploy deploy --with ", [], id="outside-a-project"),
        pytest.param("[tool.padeploy]\n", "padeploy deploy --with ", [], id="config-error"),
        pytest.param("not toml", "padeploy deploy --only ", [], id="invalid-toml"),
    ],
)
def test_completion(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    pyproject: str | None,
    line: str,
    expected: list[str],
) -> None:
    if pyproject is not None:
        (tmp_path / "pyproject.toml").write_text(pyproject)
    monkeypatch.chdir(tmp_path)
    assert complete(line) == expected
