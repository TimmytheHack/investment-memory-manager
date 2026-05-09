import argparse
import json

from .manager import MemoryManager


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a local MemoryManager demo.")
    parser.add_argument("--profile-id", default="ai_security")
    parser.add_argument("--query", default="推荐 AI security 海外早期项目，顺便看商业化")
    parser.add_argument("--mode", default="recommendation", choices=["default", "recommendation", "evaluation"])
    parser.add_argument("--limit", type=int, default=5)
    return parser


def main() -> None:
    args = build_parser().parse_args()

    with MemoryManager(":memory:") as manager:
        manager.add_feedback(
            {
                "profile_id": args.profile_id,
                "session_id": f"demo_{args.profile_id}",
                "message": "以后少推太早期的海外项目",
                "created_at": "2026-05-09T10:00:00Z",
            }
        )
        manager.add_feedback(
            {
                "profile_id": args.profile_id,
                "session_id": f"demo_{args.profile_id}",
                "message": "这个公司之前看过，GTM 弱",
                "created_at": "2026-05-09T10:05:00Z",
            }
        )
        manager.add_feedback(
            {
                "profile_id": args.profile_id,
                "session_id": f"demo_{args.profile_id}",
                "message": "A项目可以推进，但太早期先别看",
                "created_at": "2026-05-09T10:10:00Z",
            }
        )

        context = manager.get_context(
            profile_id=args.profile_id,
            query=args.query,
            limit=args.limit,
            mode=args.mode,
        )

    print(json.dumps(context, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
