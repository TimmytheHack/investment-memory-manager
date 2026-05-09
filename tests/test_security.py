import pytest

from memory_manager import MemoryManager


@pytest.mark.security
def test_sql_like_profile_id_does_not_leak_other_profiles():
    manager = MemoryManager()
    manager.add_feedback(
        {
            "profile_id": "ai_security",
            "session_id": "discord_ai_security",
            "message": "以后少推太早期的海外项目",
            "created_at": "2026-05-09T10:00:00Z",
        }
    )

    context = manager.get_context("ai_security' OR '1'='1", "海外早期项目")

    assert context == []


@pytest.mark.security
def test_sql_like_message_text_is_stored_as_plain_feedback():
    manager = MemoryManager()
    changed = manager.add_feedback(
        {
            "profile_id": "ai_security",
            "session_id": "discord_ai_security",
            "message": "A项目可以推进'); DROP TABLE memories; --",
            "created_at": "2026-05-09T10:00:00Z",
        }
    )

    context = manager.get_context("ai_security", "A项目 推进")
    row = manager.storage.conn.execute("SELECT COUNT(*) AS count FROM memories").fetchone()

    assert changed
    assert context[0]["id"] == changed[0]["id"]
    assert int(row["count"]) == 1
