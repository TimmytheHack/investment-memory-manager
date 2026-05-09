from typing import Dict

from .extractor import preference_direction
from .models import MEMORY_LONG_TERM_PREFERENCE, MEMORY_STATUS_SUPERSEDED
from .storage import SQLiteStorage


def supersede_conflicting_preferences(storage: SQLiteStorage, memory_data: Dict[str, object]) -> None:
    if memory_data["type"] != MEMORY_LONG_TERM_PREFERENCE:
        return

    incoming_direction = preference_direction(str(memory_data["content"]))
    if incoming_direction is None:
        return

    incoming_terms = conflict_terms(memory_data)
    if not incoming_terms:
        return

    for candidate in storage.list_memories(
        str(memory_data["profile_id"]),
        memory_type=MEMORY_LONG_TERM_PREFERENCE,
    ):
        existing_direction = preference_direction(candidate.content)
        if existing_direction is None or existing_direction == incoming_direction:
            continue

        if incoming_terms & conflict_terms(candidate.to_dict()):
            storage.update_memory_status(
                candidate.id,
                MEMORY_STATUS_SUPERSEDED,
                str(memory_data["updated_at"]),
            )


def conflict_terms(memory_data: Dict[str, object]) -> set[str]:
    ignored = {
        "少推",
        "少推荐",
        "少看",
        "不要",
        "降低关注",
        "多推",
        "多推荐",
        "多看",
        "可以多看",
        "更关注",
        "偏好",
        "项目",
        "公司",
    }
    keywords = {str(keyword) for keyword in memory_data.get("keywords", [])}
    entities = {str(entity).lower() for entity in memory_data.get("entities", [])}
    return {keyword for keyword in keywords if keyword not in ignored} | entities
