"""Execute the published attachment guide on synthetic input only."""

import re
from pathlib import Path

import pytest


@pytest.mark.parametrize("index", [0, 1, 2])
def test_tabular_guide(index: int) -> None:
    guide = Path(__file__).resolve().parents[1] / "docs" / "tabular.md"
    examples = re.findall(r"```python\n(.*?)```", guide.read_text(encoding="utf-8"), re.S)
    assert len(examples) == 3
    exec(compile(examples[index], str(guide), "exec"), {})
