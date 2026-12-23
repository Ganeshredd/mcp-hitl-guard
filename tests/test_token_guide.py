"""Keep the signed token guide's copy-pasteable Python example runnable."""

from pathlib import Path

import pytest


def test_signed_token_guide(capsys: pytest.CaptureFixture[str]) -> None:
    guide = Path(__file__).resolve().parents[1] / "docs" / "tokens.md"
    example = guide.read_text(encoding="utf-8").split("```python\n", 1)[1].split("```", 1)[0]
    exec(compile(example, str(guide), "exec"), {})
    assert capsys.readouterr().out == "Replay rejected\n"
