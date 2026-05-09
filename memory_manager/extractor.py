import re
import string
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set

from .models import (
    MEMORY_LONG_TERM_PREFERENCE,
    MEMORY_PROJECT_ACTION,
    MEMORY_PROJECT_NEGATIVE_FEEDBACK,
)


ACTION_PATTERNS = ["可以推进", "继续看", "值得跟", "值得关注", "follow", "跟进"]
NEGATIVE_PREFERENCE_PATTERNS = ["少推", "少推荐", "不要", "少看", "别看", "先别看", "降低关注"]
POSITIVE_PREFERENCE_PATTERNS = ["多推", "多推荐", "更关注", "多关注", "多看", "可以多看"]
PREFERENCE_PATTERNS = ["以后", "偏好"] + NEGATIVE_PREFERENCE_PATTERNS + POSITIVE_PREFERENCE_PATTERNS
NEGATIVE_PATTERNS = [
    "太弱",
    "不行",
    "商业化弱",
    "商业化太弱",
    "团队弱",
    "gtm弱",
    "gtm 弱",
    "go-to-market弱",
    "go-to-market 弱",
    "看过",
    "不推荐",
    "不值得",
]

KEYWORD_VOCAB = [
    "ai",
    "security",
    "海外",
    "出海",
    "国内",
    "早期",
    "种子轮",
    "pre-seed",
    "seed",
    "项目",
    "公司",
    "商业化",
    "gtm",
    "go-to-market",
    "团队",
    "安全",
    "网络安全",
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
    "别看",
    "先别看",
    "多推",
    "多推荐",
    "多看",
    "可以多看",
    "不要",
    "更关注",
    "多关注",
    "降低关注",
    "偏好",
    "看过",
    "太弱",
    "不行",
    "不推荐",
]

KEYWORD_ALIASES = {
    "出海": ["海外"],
    "种子轮": ["早期"],
    "pre-seed": ["早期"],
    "seed": ["早期"],
    "gtm": ["商业化"],
    "go-to-market": ["商业化"],
    "安全": ["security"],
    "网络安全": ["security"],
}

ENTITY_VOCAB = [
    "AI security",
    "ai security",
    "网络安全",
    "出海项目",
    "海外项目",
    "国内项目",
    "早期项目",
    "种子轮项目",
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


def canonicalize_content(text: str, memory_type: str) -> str:
    content = text.strip()
    content = re.sub(r"^(以后|后续|之后)[，,、\s]*", "", content)

    replacements = [
        ("少推", "少推荐"),
        ("多推", "多推荐"),
        ("商业化弱", "商业化太弱"),
        (r"gtm\s*弱", "商业化太弱"),
        (r"go-to-market\s*弱", "商业化太弱"),
    ]
    for source, target in replacements:
        content = re.sub(source, target, content, flags=re.IGNORECASE)

    if memory_type == MEMORY_LONG_TERM_PREFERENCE and content.startswith("可以多看"):
        content = "多关注" + content[len("可以多看") :]

    return content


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
