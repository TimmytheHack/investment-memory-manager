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


def test_package_demo_runs():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-m", "memory_manager.demo", "--query", "海外项目 商业化"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )

    context = json.loads(result.stdout)

    assert isinstance(context, list)
    assert context
    assert all("matched_keywords" in memory for memory in context)
