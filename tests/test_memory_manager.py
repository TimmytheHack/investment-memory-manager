from memory_manager import (
    MEMORY_LONG_TERM_PREFERENCE,
    MEMORY_PROJECT_NEGATIVE_FEEDBACK,
    MemoryManager,
)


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


def test_long_term_preference_retrieval():
    manager = MemoryManager()
    manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))

    context = manager.get_context("ai_security", "推荐 AI security 海外早期项目")

    assert context
    assert context[0]["type"] == MEMORY_LONG_TERM_PREFERENCE
    assert "海外项目" in context[0]["content"]
    assert context[0]["score"] > 0


def test_project_negative_feedback_retrieval():
    manager = MemoryManager()
    manager.add_feedback(make_message("ai_security", "这个公司之前看过，商业化太弱"))

    context = manager.get_context("ai_security", "这个公司商业化怎么样")

    assert context
    assert context[0]["type"] == MEMORY_PROJECT_NEGATIVE_FEEDBACK
    assert "商业化太弱" in context[0]["content"]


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


def test_limit_context():
    manager = MemoryManager()
    manager.add_feedback(make_message("ai_security", "以后少推太早期的海外项目"))
    manager.add_feedback(make_message("ai_security", "这个公司之前看过，商业化太弱"))
    manager.add_feedback(make_message("ai_security", "A项目可以推进"))

    context = manager.get_context("ai_security", "项目 公司 海外 商业化", limit=2)

    assert len(context) == 2
