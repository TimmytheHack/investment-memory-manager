from datetime import datetime, timezone
from typing import Dict, List

from .extractor import extract_keywords
from .models import TYPE_WEIGHTS, Memory


def parse_timestamp(value: str) -> datetime:
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    return datetime.fromisoformat(value)


def recency_score(updated_at: str, now: datetime) -> float:
    try:
        updated = parse_timestamp(updated_at)
    except ValueError:
        return 0.0
    if updated.tzinfo is None:
        updated = updated.replace(tzinfo=timezone.utc)
    age_days = max((now - updated).total_seconds() / 86400, 0)
    return max(0.0, 0.5 - min(age_days / 365, 0.5))


def score_memory(memory: Memory, query_keywords: set[str], now: datetime) -> float:
    memory_keywords = set(memory.keywords)

    if query_keywords:
        overlap = len(query_keywords & memory_keywords) / len(query_keywords)
    else:
        overlap = 0.0

    score = 0.0
    score += overlap * 2.0
    score += TYPE_WEIGHTS.get(memory.type, 1.0)
    score += memory.importance
    score += recency_score(memory.updated_at, now)
    score += min(memory.hit_count, 5) * 0.05
    return round(score, 4)


def rank_memories(memories: List[Memory], query: str, limit: int) -> List[Dict[str, object]]:
    query_keywords = set(extract_keywords(query))
    if not query_keywords:
        return []

    now = datetime.now(timezone.utc)
    scored = []

    for memory in memories:
        matched_keywords = sorted(query_keywords & set(memory.keywords))
        if not matched_keywords:
            continue

        data = memory.to_dict()
        data["score"] = score_memory(memory, query_keywords, now)
        data["matched_keywords"] = matched_keywords
        scored.append(data)

    scored.sort(key=lambda item: (item["score"], item["updated_at"]), reverse=True)
    return scored[:limit]
