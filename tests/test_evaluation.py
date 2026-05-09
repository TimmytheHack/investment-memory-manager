import json
from pathlib import Path

import pytest

from memory_manager import MemoryManager


def load_cases():
    path = Path(__file__).parent / "fixtures" / "evaluation_cases.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", load_cases(), ids=lambda case: case["name"])
def test_offline_evaluation_cases(case):
    manager = MemoryManager()

    for index, feedback in enumerate(case["feedback"]):
        manager.add_feedback(
            {
                "profile_id": case["profile_id"],
                "session_id": f"eval_{case['profile_id']}",
                "message": feedback,
                "created_at": f"2026-05-09T10:0{index}:00Z",
            }
        )

    context = manager.get_context(case["profile_id"], case["query"], mode=case.get("mode", "default"))

    assert context
    assert context[0]["type"] == case["expected_type"]
    assert case["expected_content_contains"] in context[0]["content"]
