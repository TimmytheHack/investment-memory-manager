import json
import subprocess
import sys
from pathlib import Path


def test_basic_usage_example_runs():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "examples/basic_usage.py"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )

    context = json.loads(result.stdout)

    assert isinstance(context, list)
    assert context
    assert all("score" in memory for memory in context)
