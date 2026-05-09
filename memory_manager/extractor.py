import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set

from .models import (
    MEMORY_LONG_TERM_PREFERENCE,
    MEMORY_PROJECT_ACTION,
    MEMORY_PROJECT_NEGATIVE_FEEDBACK,
)
from .normalization import canonicalize_content, normalize_text
from .rules import (
    ACTION_PATTERNS,
    ENTITY_VOCAB,
    KEYWORD_ALIASES,
    KEYWORD_VOCAB,
    NEGATIVE_PATTERNS,
    NEGATIVE_PREFERENCE_PATTERNS,
    POSITIVE_PREFERENCE_PATTERNS,
    PREFERENCE_PATTERNS,
)


def extract_keywords(text: str) -> List[str]:
    lowered = text.lower()
    keywords: Set[str] = set()

    for keyword in KEYWORD_VOCAB:
        if keyword.lower() in lowered:
            keywords.add(keyword.lower())

    for token in re.findall(r"[a-zA-Z][a-zA-Z0-9_-]*", text):
        keywords.add(token.lower())

    for keyword in list(keywords):
        for alias in KEYWORD_ALIASES.get(keyword, []):
            keywords.add(alias)

    return sorted(keywords)


def extract_entities(text: str) -> List[str]:
    lowered = text.lower()
    entities = []
    for entity in ENTITY_VOCAB:
        if entity.lower() in lowered:
            entities.append(entity)
    return entities


def classify_memory(text: str) -> Optional[str]:
    lowered = text.lower()

    if any(pattern.lower() in lowered for pattern in PREFERENCE_PATTERNS):
        return MEMORY_LONG_TERM_PREFERENCE
    if any(pattern.lower() in lowered for pattern in NEGATIVE_PATTERNS):
        return MEMORY_PROJECT_NEGATIVE_FEEDBACK
    if any(pattern.lower() in lowered for pattern in ACTION_PATTERNS):
        return MEMORY_PROJECT_ACTION
    return None


def preference_direction(text: str) -> Optional[str]:
    lowered = text.lower()
    if any(pattern.lower() in lowered for pattern in NEGATIVE_PREFERENCE_PATTERNS):
        return "negative"
    if any(pattern.lower() in lowered for pattern in POSITIVE_PREFERENCE_PATTERNS):
        return "positive"
    return None


def importance_for(memory_type: str) -> float:
    if memory_type == MEMORY_LONG_TERM_PREFERENCE:
        return 0.9
    if memory_type == MEMORY_PROJECT_NEGATIVE_FEEDBACK:
        return 0.8
    if memory_type == MEMORY_PROJECT_ACTION:
        return 0.7
    return 0.5


def expires_at_for(memory_type: str, created_at: str) -> Optional[str]:
    if memory_type != MEMORY_PROJECT_ACTION:
        return None

    normalized = created_at[:-1] + "+00:00" if created_at.endswith("Z") else created_at
    expires_at = datetime.fromisoformat(normalized) + timedelta(days=90)
    return expires_at.isoformat().replace("+00:00", "Z")


def extract_memory(message: Dict[str, str]) -> Optional[Dict[str, object]]:
    memories = extract_memories(message)
    if not memories:
        return None
    return memories[0]


def extract_memories(message: Dict[str, str]) -> List[Dict[str, object]]:
    text = message["message"].strip()
    memories = []

    for segment in split_feedback_segments(text):
        memory = build_memory(message, segment)
        if memory is not None:
            memories.append(memory)

    return memories


def split_feedback_segments(text: str) -> List[str]:
    segments = [
        segment.strip()
        for segment in re.split(r"[。；;\n]|(?:，|,)?\s*(?:但是|但|不过)\s*", text)
        if segment.strip()
    ]
    return segments or [text.strip()]


def build_memory(message: Dict[str, str], text: str) -> Optional[Dict[str, object]]:
    memory_type = classify_memory(text)
    if memory_type is None:
        return None
    content = canonicalize_content(text, memory_type)

    return {
        "profile_id": message["profile_id"],
        "session_id": message.get("session_id", ""),
        "type": memory_type,
        "content": content,
        "source_message": text,
        "entities": extract_entities(content),
        "keywords": extract_keywords(content),
        "normalized_content": normalize_text(content),
        "created_at": message["created_at"],
        "updated_at": message["created_at"],
        "importance": importance_for(memory_type),
        "hit_count": 1,
        "expires_at": expires_at_for(memory_type, message["created_at"]),
        "status": "active",
    }


def token_overlap(left: List[str], right: List[str]) -> float:
    left_set = set(left)
    right_set = set(right)
    if not left_set and not right_set:
        return 0.0
    return len(left_set & right_set) / len(left_set | right_set)
