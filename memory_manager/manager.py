from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
import re
from typing import Dict, List, Optional, Union

from .extractor import extract_memories, preference_direction, token_overlap
from .models import MEMORY_LONG_TERM_PREFERENCE, MEMORY_STATUS_SUPERSEDED, Memory
from .retrieval import rank_memories
from .storage import SQLiteStorage


MAX_PROFILE_ID_LENGTH = 128
MAX_SESSION_ID_LENGTH = 128
MAX_MESSAGE_LENGTH = 4000
IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


class MemoryManager:
    def __init__(self, db_path: Union[str, Path] = ":memory:") -> None:
        self.storage = SQLiteStorage(db_path)

    def close(self) -> None:
        self.storage.close()

    def __enter__(self) -> "MemoryManager":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()

    def add_feedback(self, message: Dict[str, str]) -> List[Dict[str, object]]:
        self._validate_message(message)

        with self.storage.transaction():
            self.storage.save_feedback(message)

            memory_items = extract_memories(message)
            if not memory_items:
                return []

            changed = []
            for memory_data in memory_items:
                self._supersede_conflicting_preferences(memory_data)
                duplicate = self._find_duplicate(memory_data)
                if duplicate is not None:
                    memory = self.storage.merge_memory(duplicate, memory_data)
                else:
                    memory = self.storage.insert_memory(memory_data)
                changed.append(memory.to_dict())

        return changed

    def get_context(
        self,
        profile_id: str,
        query: str,
        limit: int = 5,
        mode: str = "default",
    ) -> List[Dict[str, object]]:
        if limit <= 0:
            return []
        if not isinstance(profile_id, str) or not profile_id.strip():
            return []
        if not isinstance(query, str) or not query.strip():
            return []

        candidates = self.storage.list_memories(profile_id)
        return rank_memories(candidates, query, limit, mode=mode)

    def expire_memories(self, now: str) -> int:
        self._validate_timestamp(now)
        return self.storage.expire_memories(now)

    def _find_duplicate(self, memory_data: Dict[str, object]) -> Optional[Memory]:
        candidates = self.storage.list_memories(
            str(memory_data["profile_id"]),
            memory_type=str(memory_data["type"]),
        )
        incoming_keywords = list(memory_data["keywords"])

        for candidate in candidates:
            if candidate.type != memory_data["type"]:
                continue
            if candidate.normalized_content == memory_data["normalized_content"]:
                return candidate
            if token_overlap(candidate.keywords, incoming_keywords) >= 0.8:
                return candidate
        return None

    def _supersede_conflicting_preferences(self, memory_data: Dict[str, object]) -> None:
        if memory_data["type"] != MEMORY_LONG_TERM_PREFERENCE:
            return

        incoming_direction = preference_direction(str(memory_data["content"]))
        if incoming_direction is None:
            return

        incoming_terms = self._conflict_terms(memory_data)
        if not incoming_terms:
            return

        for candidate in self.storage.list_memories(
            str(memory_data["profile_id"]),
            memory_type=MEMORY_LONG_TERM_PREFERENCE,
        ):
            existing_direction = preference_direction(candidate.content)
            if existing_direction is None or existing_direction == incoming_direction:
                continue

            if incoming_terms & self._conflict_terms(candidate.to_dict()):
                self.storage.update_memory_status(
                    candidate.id,
                    MEMORY_STATUS_SUPERSEDED,
                    str(memory_data["updated_at"]),
                )

    def _conflict_terms(self, memory_data: Dict[str, object]) -> set[str]:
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

    def _validate_message(self, message: Mapping[str, object]) -> None:
        if not isinstance(message, Mapping):
            raise ValueError("message must be a mapping")

        required = ["profile_id", "message", "created_at"]
        missing = [key for key in required if not message.get(key)]
        if missing:
            joined = ", ".join(missing)
            raise ValueError(f"missing required message fields: {joined}")

        self._validate_text_field(message, "profile_id", MAX_PROFILE_ID_LENGTH)
        self._validate_identifier(str(message["profile_id"]), "profile_id")
        self._validate_text_field(message, "message", MAX_MESSAGE_LENGTH)
        self._validate_text_field(message, "created_at", 64)

        if "session_id" in message and message["session_id"] is not None:
            self._validate_text_field(message, "session_id", MAX_SESSION_ID_LENGTH)
            self._validate_identifier(str(message["session_id"]), "session_id")

        self._validate_timestamp(str(message["created_at"]))

    def _validate_text_field(
        self,
        message: Mapping[str, object],
        field: str,
        max_length: int,
    ) -> None:
        value = message[field]
        if not isinstance(value, str):
            raise ValueError(f"{field} must be a string")
        if not value.strip():
            raise ValueError(f"{field} must not be empty")
        if len(value) > max_length:
            raise ValueError(f"{field} exceeds max length {max_length}")

    def _validate_identifier(self, value: str, field: str) -> None:
        if not IDENTIFIER_PATTERN.fullmatch(value):
            raise ValueError(f"{field} may only contain letters, numbers, underscores, and hyphens")

    def _validate_timestamp(self, value: str) -> None:
        normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
        try:
            datetime.fromisoformat(normalized)
        except ValueError as exc:
            raise ValueError("created_at must be an ISO 8601 timestamp") from exc
