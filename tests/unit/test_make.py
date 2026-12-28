import runpy
from pathlib import Path
from unittest.mock import patch

import pytest


def test_make_without_sphinx(monkeypatch: pytest.MonkeyPatch) -> None:
    """Help works without documentation tools, but building still requires them."""
    runner = pytest.importorskip("typer.testing").CliRunner()
    monkeypatch.setattr("shutil.which", lambda _: None)
    app = runpy.run_path(str(Path(__file__).parents[2] / "make.py"))["app"]

    for args in (["--help"], ["test", "--help"], ["html", "--help"]):
        result = runner.invoke(app, args)
        assert result.exit_code == 0, result.output
        assert "Usage:" in result.output

    with patch("subprocess.run") as run:
        result = runner.invoke(app, ["html"])
        run.assert_not_called()
    assert result.exit_code == 1
    assert "Command-line tools not found: sphinx-build, sphinx-autobuild" in result.output
