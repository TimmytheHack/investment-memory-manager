import time

import pytest

from memory_manager import MemoryManager


@pytest.mark.slow
def test_thousand_feedback_workload_smoke():
    manager = MemoryManager()
    started = time.perf_counter()

    for index in range(1000):
        region = "海外" if index % 2 == 0 else "国内"
        manager.add_feedback(
            {
                "profile_id": f"profile_{index % 10}",
                "session_id": "load_test",
                "message": f"以后少推{region}早期项目 {index}",
                "created_at": "2026-05-09T10:00:00Z",
            }
        )

    context = manager.get_context("profile_0", "海外早期项目", limit=5)
    elapsed = time.perf_counter() - started

    assert len(context) <= 5
    assert context
    assert elapsed < 5.0
