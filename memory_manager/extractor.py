import re
import string
from typing import Dict, List, Optional, Set

from .models import (
    MEMORY_LONG_TERM_PREFERENCE,
    MEMORY_PROJECT_ACTION,
    MEMORY_PROJECT_NEGATIVE_FEEDBACK,
)


ACTION_PATTERNS = ["可以推进", "继续看", "值得跟", "值得关注", "follow", "跟进"]
NEGATIVE_PREFERENCE_PATTERNS = ["少推", "少推荐", "不要", "少看", "降低关注"]
POSITIVE_PREFERENCE_PATTERNS = ["多推", "多推荐", "更关注", "多看", "可以多看"]
PREFERENCE_PATTERNS = ["以后", "偏好"] + NEGATIVE_PREFERENCE_PATTERNS + POSITIVE_PREFERENCE_PATTERNS
NEGATIVE_PATTERNS = ["太弱", "不行", "商业化弱", "商业化太弱", "团队弱", "看过", "不推荐", "不值得"]

KEYWORD_VOCAB = [
    "ai",
    "security",
    "海外",
    "国内",
    "早期",
    "项目",
    "公司",
    "商业化",
    "团队",
    "融资",
    "市场",
    "推进",
    "继续看",
    "值得跟",
    "follow",
    "跟进",
    "少推",
    "少推荐",
    "少看",
    "多推",
    "多推荐",
    "多看",
    "可以多看",
    "不要",
    "更关注",
    "降低关注",
    "偏好",
    "看过",
    "太弱",
    "不行",
    "不推荐",
]

ENTITY_VOCAB = [
    "AI security",
    "ai security",
    "海外项目",
    "国内项目",
    "早期项目",
    "商业化",
    "团队",
]


def normalize_text(text: str) -> str:
    lowered = text.lower()
    punctuation = string.punctuation + "，。！？、；：（）【】《》“”‘’"
    table = str.maketrans("", "", punctuation)
    return re.sub(r"\s+", "", lowered.translate(table))


def extract_keywords(text: str) -> List[str]:
    lowered = text.lower()
    keywords: Set[str] = set()

    for keyword in KEYWORD_VOCAB:
        if keyword.lower() in lowered:
            keywords.add(keyword.lower())

    for token in re.findall(r"[a-zA-Z][a-zA-Z0-9_-]*", text):
        keywords.add(token.lower())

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


def extract_memory(message: Dict[str, str]) -> Optional[Dict[str, object]]:
    text = message["message"].strip()
    memory_type = classify_memory(text)
    if memory_type is None:
        return None

    return {
        "profile_id": message["profile_id"],
        "session_id": message.get("session_id", ""),
        "type": memory_type,
        "content": text,
        "source_message": text,
        "entities": extract_entities(text),
        "keywords": extract_keywords(text),
        "normalized_content": normalize_text(text),
        "created_at": message["created_at"],
        "updated_at": message["created_at"],
        "importance": importance_for(memory_type),
        "hit_count": 1,
        "status": "active",
    }


def token_overlap(left: List[str], right: List[str]) -> float:
    left_set = set(left)
    right_set = set(right)
    if not left_set and not right_set:
        return 0.0
    return len(left_set & right_set) / len(left_set | right_set)
