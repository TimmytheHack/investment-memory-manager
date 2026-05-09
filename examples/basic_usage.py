import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from memory_manager import MemoryManager


def main() -> None:
    with MemoryManager(":memory:") as manager:
        manager.add_feedback(
            {
                "profile_id": "ai_security",
                "session_id": "discord_ai_security",
                "message": "以后少推太早期的海外项目",
                "created_at": "2026-05-09T10:00:00Z",
            }
        )
        manager.add_feedback(
            {
                "profile_id": "ai_security",
                "session_id": "discord_ai_security",
                "message": "这个公司之前看过，商业化太弱",
                "created_at": "2026-05-09T10:05:00Z",
            }
        )
        manager.add_feedback(
            {
                "profile_id": "ai_security",
                "session_id": "discord_ai_security",
                "message": "以后可以多看海外 AI security",
                "created_at": "2026-05-10T10:00:00Z",
            }
        )

        context = manager.get_context(
            profile_id="ai_security",
            query="推荐 AI security 海外早期项目，顺便看商业化",
            limit=5,
        )

    print(json.dumps(context, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
