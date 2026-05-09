import sqlite3

import pytest

from memory_manager import (
    MEMORY_LONG_TERM_PREFERENCE,
    MEMORY_PROJECT_ACTION,
    MEMORY_PROJECT_NEGATIVE_FEEDBACK,
    MemoryManager,
)
from memory_manager.mock_llm import MockLLMExtractor
from memory_manager.models import MEMORY_STATUS_ACTIVE, MEMORY_STATUS_EXPIRED, MEMORY_STATUS_SUPERSEDED


def make_message(profile_id, text, created_at="2026-05-09T10:00:00Z"):
    return {
        "profile_id": profile_id,
        "session_id": f"discord_{profile_id}",
        "message": text,
        "created_at": created_at,
    }


def test_profile_isolation():
    manager = MemoryManager()
    manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))
    manager.add_feedback(make_message("robotics", "以后多推国内机器人项目"))

    context = manager.get_context("robotics", "推荐 AI security 海外早期项目")

    assert len(context) == 1
    assert context[0]["profile_id"] == "robotics"
    assert "机器人" in context[0]["content"]


def test_same_text_different_profiles_not_merged():
    manager = MemoryManager()
    ai_memory = manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))[0]
    robotics_memory = manager.add_feedback(make_message("robotics", "以后少推太早期的海外项目"))[0]

    ai_context = manager.get_context("ai_security", "海外早期项目")
    robotics_context = manager.get_context("robotics", "海外早期项目")

    assert ai_memory["id"] != robotics_memory["id"]
    assert ai_context[0]["id"] == ai_memory["id"]
    assert robotics_context[0]["id"] == robotics_memory["id"]


def test_long_term_preference_retrieval():
    manager = MemoryManager()
    changed = manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))

    context = manager.get_context("ai_security", "推荐 AI security 海外早期项目")

    assert changed[0]["content"] == "少推荐太早期的海外项目"
    assert changed[0]["source_message"] == "以后少推太早期的海外项目"
    assert context
    assert context[0]["type"] == MEMORY_LONG_TERM_PREFERENCE
    assert "海外项目" in context[0]["content"]
    assert context[0]["score"] > 0


def test_project_negative_feedback_retrieval():
    manager = MemoryManager()
    changed = manager.add_feedback(make_message("ai_security", "这个公司之前看过，GTM 弱"))

    context = manager.get_context("ai_security", "这个公司商业化怎么样")

    assert changed[0]["content"] == "这个公司之前看过，商业化太弱"
    assert context
    assert context[0]["type"] == MEMORY_PROJECT_NEGATIVE_FEEDBACK
    assert "商业化太弱" in context[0]["content"]


def test_keyword_aliases_support_investment_terms():
    manager = MemoryManager()
    changed = manager.add_feedback(make_message("ai_security", "以后少推出海种子轮网络安全项目"))

    context = manager.get_context("ai_security", "海外早期 security 项目")

    assert {"海外", "早期", "security"}.issubset(set(changed[0]["keywords"]))
    assert context
    assert context[0]["id"] == changed[0]["id"]


def test_mixed_feedback_extracts_multiple_memories():
    manager = MemoryManager()

    changed = manager.add_feedback(make_message("ai_security", "A项目可以推进，但太早期先别看"))

    assert len(changed) == 2
    assert {memory["type"] for memory in changed} == {
        MEMORY_PROJECT_ACTION,
        MEMORY_LONG_TERM_PREFERENCE,
    }
    assert manager.get_context("ai_security", "A项目推进")[0]["type"] == MEMORY_PROJECT_ACTION
    assert manager.get_context("ai_security", "早期项目")[0]["type"] == MEMORY_LONG_TERM_PREFERENCE


def test_duplicate_feedback_merge():
    manager = MemoryManager()
    first = manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))
    second = manager.add_feedback(
        make_message("ai_security", "以后少推太早期的海外项目", "2026-05-10T10:00:00Z")
    )

    context = manager.get_context("ai_security", "海外早期项目")

    assert first[0]["id"] == second[0]["id"]
    assert len(context) == 1
    assert context[0]["hit_count"] == 2
    assert context[0]["updated_at"] == "2026-05-10T10:00:00Z"


def test_similar_preferences_with_different_regions_do_not_merge():
    manager = MemoryManager()
    overseas = manager.add_feedback(make_message("ai_security", "以后少推海外 seed security"))[0]
    domestic = manager.add_feedback(
        make_message("ai_security", "以后少推国内 seed security", "2026-05-10T10:00:00Z")
    )[0]

    overseas_context = manager.get_context("ai_security", "海外 seed security")
    domestic_context = manager.get_context("ai_security", "国内 seed security")
    active_memories = manager.storage.list_memories("ai_security")

    assert overseas["id"] != domestic["id"]
    assert len(active_memories) == 2
    assert overseas_context[0]["id"] == overseas["id"]
    assert domestic_context[0]["id"] == domestic["id"]


def test_same_direction_preferences_do_not_supersede_each_other():
    manager = MemoryManager()
    first = manager.add_feedback(make_message("ai_security", "以后少推海外早期项目"))[0]
    second = manager.add_feedback(
        make_message("ai_security", "以后少推国内早期项目", "2026-05-10T10:00:00Z")
    )[0]

    all_memories = manager.storage.list_memories("ai_security", status=None)

    assert {memory.id for memory in all_memories} == {first["id"], second["id"]}
    assert all(memory.status == MEMORY_STATUS_ACTIVE for memory in all_memories)


def test_conflicting_preferences_in_different_profiles_do_not_supersede():
    manager = MemoryManager()
    ai_memory = manager.add_feedback(make_message("ai_security", "以后少推海外 AI security 项目"))[0]
    robotics_memory = manager.add_feedback(
        make_message("robotics", "以后可以多看海外 AI security", "2026-05-10T10:00:00Z")
    )[0]

    ai_memories = manager.storage.list_memories("ai_security", status=None)
    robotics_memories = manager.storage.list_memories("robotics", status=None)

    assert ai_memories[0].id == ai_memory["id"]
    assert robotics_memories[0].id == robotics_memory["id"]
    assert ai_memories[0].status == MEMORY_STATUS_ACTIVE
    assert robotics_memories[0].status == MEMORY_STATUS_ACTIVE


def test_limit_context():
    manager = MemoryManager()
    manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))
    manager.add_feedback(make_message("ai_security", "这个公司之前看过，商业化太弱"))
    manager.add_feedback(make_message("ai_security", "A项目可以推进"))

    context = manager.get_context("ai_security", "项目 公司 海外 商业化", limit=2)

    assert len(context) == 2


def test_context_mode_changes_type_priority():
    manager = MemoryManager()
    preference = manager.add_feedback(make_message("ai_security", "以后少推海外项目"))[0]
    negative = manager.add_feedback(make_message("ai_security", "海外项目之前看过，商业化太弱"))[0]

    recommendation = manager.get_context("ai_security", "海外项目 商业化", mode="recommendation")
    evaluation = manager.get_context("ai_security", "海外项目 商业化", mode="evaluation")

    assert recommendation[0]["id"] == preference["id"]
    assert evaluation[0]["id"] == negative["id"]


def test_recency_score_prefers_newer_equivalent_memory():
    manager = MemoryManager()
    older = manager.add_feedback(make_message("ai_security", "以后少推海外项目", "2026-01-01T00:00:00Z"))[0]
    newer = manager.add_feedback(make_message("ai_security", "以后少推国内项目", "2026-05-01T00:00:00Z"))[0]

    context = manager.get_context("ai_security", "项目")

    assert [item["id"] for item in context] == [newer["id"], older["id"]]
    assert context[0]["score"] > context[1]["score"]


def test_project_action_expires_after_ttl():
    manager = MemoryManager()
    action = manager.add_feedback(make_message("ai_security", "A项目可以推进", "2026-01-01T00:00:00Z"))[0]

    expired_count = manager.expire_memories("2026-04-02T00:00:00Z")
    all_memories = manager.storage.list_memories("ai_security", status=None)
    expired = next(memory for memory in all_memories if memory.id == action["id"])

    assert action["expires_at"] == "2026-04-01T00:00:00Z"
    assert expired_count == 1
    assert expired.status == MEMORY_STATUS_EXPIRED
    assert manager.get_context("ai_security", "A项目推进") == []


def test_long_term_preference_does_not_hard_expire():
    manager = MemoryManager()
    preference = manager.add_feedback(
        make_message("ai_security", "以后少推太早期的海外项目", "2026-01-01T00:00:00Z")
    )[0]

    expired_count = manager.expire_memories("2027-01-01T00:00:00Z")
    active = manager.storage.list_memories("ai_security")[0]

    assert preference["expires_at"] is None
    assert expired_count == 0
    assert active.status == MEMORY_STATUS_ACTIVE


def test_empty_query_returns_empty_context():
    manager = MemoryManager()
    manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))

    assert manager.get_context("ai_security", "") == []
    assert manager.get_context("ai_security", "   ") == []


def test_unrelated_query_returns_empty_context():
    manager = MemoryManager()
    manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))

    assert manager.get_context("ai_security", "机器人商业化") == []


def test_limit_zero_returns_empty_context():
    manager = MemoryManager()
    manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))

    assert manager.get_context("ai_security", "海外项目", limit=0) == []
    assert manager.get_context("ai_security", "海外项目", limit=-1) == []


def test_unknown_feedback_saved_without_memory():
    manager = MemoryManager()

    changed = manager.add_feedback(make_message("ai_security", "收到，晚点再看"))

    assert changed == []
    assert manager.storage.count_feedback() == 1
    assert manager.get_context("ai_security", "海外项目") == []


def test_mock_llm_extractor_is_deterministic_and_local():
    extractor = MockLLMExtractor()
    message = make_message("ai_security", "A项目可以推进，但太早期先别看")

    memories = extractor.extract(message)

    assert len(memories) == 2
    assert {memory["type"] for memory in memories} == {
        MEMORY_PROJECT_ACTION,
        MEMORY_LONG_TERM_PREFERENCE,
    }


def test_conflict_preference_supersedes_old_memory():
    manager = MemoryManager()
    old_memory = manager.add_feedback(make_message("ai_security", "以后少推海外 AI security 项目"))[0]
    new_memory = manager.add_feedback(
        make_message("ai_security", "以后可以多看海外 AI security", "2026-05-10T10:00:00Z")
    )[0]

    all_memories = manager.storage.list_memories("ai_security", status=None)
    old_record = next(memory for memory in all_memories if memory.id == old_memory["id"])
    context = manager.get_context("ai_security", "海外 AI security 项目")

    assert old_record.status == MEMORY_STATUS_SUPERSEDED
    assert len(context) == 1
    assert context[0]["id"] == new_memory["id"]
    assert "多关注" in context[0]["content"]


def test_missing_required_fields():
    manager = MemoryManager()

    with pytest.raises(ValueError, match="missing required message fields"):
        manager.add_feedback({"profile_id": "ai_security", "created_at": "2026-05-09T10:00:00Z"})


def test_message_must_be_mapping():
    manager = MemoryManager()

    with pytest.raises(ValueError, match="message must be a mapping"):
        manager.add_feedback(["not", "a", "mapping"])


def test_invalid_created_at():
    manager = MemoryManager()
    message = make_message("ai_security", "以后少推太早期的海外项目", "not-a-date")

    with pytest.raises(ValueError, match="ISO 8601"):
        manager.add_feedback(message)


def test_invalid_profile_id_characters_rejected():
    manager = MemoryManager()
    message = make_message("../ai_security", "以后少推太早期的海外项目")

    with pytest.raises(ValueError, match="profile_id may only contain"):
        manager.add_feedback(message)


def test_invalid_session_id_characters_rejected():
    manager = MemoryManager()
    message = make_message("ai_security", "以后少推太早期的海外项目")
    message["session_id"] = "discord ai security"

    with pytest.raises(ValueError, match="session_id may only contain"):
        manager.add_feedback(message)


def test_non_string_field_rejected():
    manager = MemoryManager()
    message = make_message("ai_security", "以后少推太早期的海外项目")
    message["profile_id"] = 123

    with pytest.raises(ValueError, match="profile_id must be a string"):
        manager.add_feedback(message)


def test_message_length_limit():
    manager = MemoryManager()
    message = make_message("ai_security", "可以推进" * 1001)

    with pytest.raises(ValueError, match="message exceeds max length"):
        manager.add_feedback(message)


def test_sqlite_persistence_after_reopen(tmp_path):
    db_path = tmp_path / "memory.db"

    manager = MemoryManager(db_path)
    manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))
    manager.close()

    reopened = MemoryManager(db_path)
    context = reopened.get_context("ai_security", "海外早期项目")

    assert len(context) == 1
    assert context[0]["profile_id"] == "ai_security"
    assert "海外项目" in context[0]["content"]


def test_context_manager_closes_and_persists(tmp_path):
    db_path = tmp_path / "memory.db"

    with MemoryManager(db_path) as manager:
        manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))

    with MemoryManager(db_path) as reopened:
        context = reopened.get_context("ai_security", "海外早期项目")

    assert len(context) == 1
    assert "海外项目" in context[0]["content"]


def test_existing_database_without_expires_at_is_migrated(tmp_path):
    db_path = tmp_path / "legacy_memory.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE feedback_messages (
            id TEXT PRIMARY KEY,
            profile_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
            stored_at TEXT NOT NULL
        );

        CREATE TABLE memories (
            id TEXT PRIMARY KEY,
            profile_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            type TEXT NOT NULL,
            content TEXT NOT NULL,
            source_message TEXT NOT NULL,
            entities_json TEXT NOT NULL,
            keywords_json TEXT NOT NULL,
            normalized_content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            importance REAL NOT NULL,
            hit_count INTEGER NOT NULL,
            status TEXT NOT NULL
        );
        """
    )
    conn.close()

    with MemoryManager(db_path) as manager:
        columns = {
            row["name"]
            for row in manager.storage.conn.execute("PRAGMA table_info(memories)").fetchall()
        }
        changed = manager.add_feedback(make_message("ai_security", "A项目可以推进"))
        context = manager.get_context("ai_security", "A项目推进")

    assert "expires_at" in columns
    assert changed[0]["expires_at"] == "2026-08-07T10:00:00Z"
    assert context[0]["id"] == changed[0]["id"]


def test_add_feedback_rolls_back_when_memory_write_fails(monkeypatch):
    manager = MemoryManager()

    def fail_insert(memory_data):
        raise RuntimeError("simulated memory write failure")

    monkeypatch.setattr(manager.storage, "insert_memory", fail_insert)

    with pytest.raises(RuntimeError, match="simulated memory write failure"):
        manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))

    assert manager.storage.count_feedback() == 0
    assert manager.get_context("ai_security", "海外早期项目") == []


def test_add_feedback_rolls_back_when_merge_fails(monkeypatch):
    manager = MemoryManager()
    original = manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))[0]

    def fail_merge(existing, incoming):
        raise RuntimeError("simulated memory merge failure")

    monkeypatch.setattr(manager.storage, "merge_memory", fail_merge)

    with pytest.raises(RuntimeError, match="simulated memory merge failure"):
        manager.add_feedback(
            make_message("ai_security", "以后少推太早期的海外项目", "2026-05-10T10:00:00Z")
        )

    context = manager.get_context("ai_security", "海外早期项目")

    assert manager.storage.count_feedback() == 1
    assert len(context) == 1
    assert context[0]["id"] == original["id"]
    assert context[0]["hit_count"] == 1
    assert context[0]["updated_at"] == original["updated_at"]


def test_add_feedback_rolls_back_when_conflict_status_update_fails(monkeypatch):
    manager = MemoryManager()
    old_memory = manager.add_feedback(make_message("ai_security", "以后少推海外 AI security 项目"))[0]

    def fail_status_update(memory_id, status, updated_at):
        raise RuntimeError("simulated status update failure")

    monkeypatch.setattr(manager.storage, "update_memory_status", fail_status_update)

    with pytest.raises(RuntimeError, match="simulated status update failure"):
        manager.add_feedback(
            make_message("ai_security", "以后可以多看海外 AI security", "2026-05-10T10:00:00Z")
        )

    all_memories = manager.storage.list_memories("ai_security", status=None)
    context = manager.get_context("ai_security", "海外 AI security 项目")

    assert manager.storage.count_feedback() == 1
    assert len(all_memories) == 1
    assert all_memories[0].id == old_memory["id"]
    assert all_memories[0].status == MEMORY_STATUS_ACTIVE
    assert context[0]["id"] == old_memory["id"]


def test_corrupt_json_memory_fields_fallback_to_empty_lists():
    manager = MemoryManager()
    memory = manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))[0]
    manager.storage.conn.execute(
        "UPDATE memories SET entities_json = ?, keywords_json = ? WHERE id = ?",
        ("not-json", '{"not": "a-list"}', memory["id"]),
    )
    manager.storage.conn.commit()

    rows = manager.storage.list_memories("ai_security")

    assert rows[0].entities == []
    assert rows[0].keywords == []
    assert manager.get_context("ai_security", "海外早期项目") == []


def test_invalid_memory_timestamp_uses_zero_recency_score():
    manager = MemoryManager()
    memory = manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))[0]
    manager.storage.conn.execute(
        "UPDATE memories SET updated_at = ? WHERE id = ?",
        ("not-a-date", memory["id"]),
    )
    manager.storage.conn.commit()

    context = manager.get_context("ai_security", "海外早期项目")

    assert len(context) == 1
    assert context[0]["id"] == memory["id"]
    assert context[0]["score"] > 0
