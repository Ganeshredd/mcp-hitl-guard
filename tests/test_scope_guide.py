"""Run the published workspace policy example as part of the test suite."""

from pathlib import Path

import pytest


def test_scope_guide(capsys: pytest.CaptureFixture[str]) -> None:
    guide = Path(__file__).resolve().parents[1] / "docs" / "scope.md"
    example = guide.read_text(encoding="utf-8").split("```python\n", 1)[1].split("```", 1)[0]
    exec(compile(example, str(guide), "exec"), {})
    assert capsys.readouterr().out == "Workspace denied\nPermission denied\n"
