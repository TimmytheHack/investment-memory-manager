import json
from collections import Counter
from pathlib import Path

import pytest

from memory_manager import MemoryManager


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "dialogue_scenario_cases.json"
DEFAULT_CREATED_AT = "2026-05-09T10:00:00Z"


def load_dialogue_cases():
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def make_message(case, text, created_at=DEFAULT_CREATED_AT):
    return {
        "profile_id": case["profile_id"],
        "session_id": case["session_id"],
        "message": text,
        "created_at": created_at,
    }


def replay_case(manager, case):
    changed = []
    if "feedback_messages" in case:
        for item in case["feedback_messages"]:
            changed.extend(manager.add_feedback(make_message(case, item["message"], item["created_at"])))
        return changed

    for index, text in enumerate(case.get("feedback", [])):
        created_at = f"2026-05-09T10:{index:02d}:00Z"
        changed.extend(manager.add_feedback(make_message(case, text, created_at)))
    return changed


def assert_query_case(manager, case, query_case):
    context = manager.get_context(
        case["profile_id"],
        query_case["query"],
        mode=query_case.get("mode", "default"),
    )

    if "expected_result_count" in query_case:
        assert len(context) == query_case["expected_result_count"]
        return

    assert context
    assert context[0]["type"] == query_case["expected_top_type"]
    assert query_case["expected_content_contains"] in context[0]["content"]


@pytest.mark.parametrize(
    "case",
    load_dialogue_cases()["current_behavior"],
    ids=lambda case: case["id"],
)
def test_current_dialogue_scenario_cases(case, tmp_path):
    db_path = tmp_path / "dialogue_scenarios.db"
    manager = MemoryManager(db_path if "sqlite_persistence" in case.get("test_focus", []) else ":memory:")

    changed = replay_case(manager, case)

    if "expected_changed_memory_count" in case:
        assert len(changed) == case["expected_changed_memory_count"]

    if "expected_changed_memory_types" in case:
        assert [item["type"] for item in changed] == case["expected_changed_memory_types"]

    if "expected_status_counts" in case:
        status_counts = Counter(
            memory.status for memory in manager.storage.list_memories(case["profile_id"], status=None)
        )
        for status, expected_count in case["expected_status_counts"].items():
            assert status_counts[status] == expected_count

    if "expected_expires_at" in case:
        assert changed[0]["expires_at"] == case["expected_expires_at"]

    for expire_check in case.get("expire_checks", []):
        assert manager.expire_memories(expire_check["now"]) == expire_check["expected_expired_count"]

    if "sqlite_persistence" in case.get("test_focus", []):
        manager.close()
        manager = MemoryManager(db_path)

    for query_case in case.get("query_cases", []):
        assert_query_case(manager, case, query_case)

    manager.close()


def test_aspirational_dialogue_cases_are_documented():
    data = load_dialogue_cases()

    assert data["aspirational_quality"]
    for case in data["aspirational_quality"]:
        assert case["id"].startswith("SCN-")
        assert case["desired_memory_targets"]
        assert case["missing_capabilities"]


@pytest.mark.parametrize(
    "case",
    load_dialogue_cases()["validation_behavior"],
    ids=lambda case: case["id"],
)
def test_dialogue_validation_scenarios(case):
    if "accepted_created_at_values" in case:
        for created_at in case["accepted_created_at_values"]:
            manager = MemoryManager()
            manager.add_feedback(make_message(case, case["message"], created_at))

            context = manager.get_context(case["profile_id"], case["query"])

            assert context
            assert context[0]["type"] == case["expected_top_type"]
            manager.close()
        return

    message = make_message(case, case["message"], case.get("created_at", DEFAULT_CREATED_AT))
    for field in case.get("omit_fields", []):
        message.pop(field, None)

    manager = MemoryManager()
    with pytest.raises(ValueError, match=case["expected_error_match"]):
        manager.add_feedback(message)
    manager.close()


@pytest.mark.parametrize(
    "case",
    load_dialogue_cases()["profile_isolation_behavior"],
    ids=lambda case: case["id"],
)
def test_dialogue_profile_isolation_scenarios(case):
    manager = MemoryManager()
    for item in case["setup"]:
        manager.add_feedback(
            {
                "profile_id": item["profile_id"],
                "session_id": item["session_id"],
                "message": item["message"],
                "created_at": item["created_at"],
            }
        )

    for query_case in case["query_cases"]:
        context = manager.get_context(query_case["profile_id"], query_case["query"])
        if "expected_result_count" in query_case:
            assert len(context) == query_case["expected_result_count"]
            continue

        assert context
        assert context[0]["profile_id"] == query_case["expected_top_profile_id"]
        assert context[0]["type"] == query_case["expected_top_type"]
        assert query_case["expected_content_contains"] in context[0]["content"]

    manager.close()
