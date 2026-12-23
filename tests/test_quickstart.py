"""Smoke-test the documented quickstart as a standalone command."""

import subprocess
import sys
from pathlib import Path


def test_quickstart_example() -> None:
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, str(root / "examples" / "quickstart.py")],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.splitlines() == [
        "Confirmation required; no note created",
        "Approved note created",
        "Replay rejected",
    ]
    assert not result.stderr
