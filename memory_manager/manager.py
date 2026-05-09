from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union

from .extractor import extract_memory, token_overlap
from .models import Memory
from .retrieval import rank_memories
from .storage import SQLiteStorage


MAX_PROFILE_ID_LENGTH = 128
MAX_SESSION_ID_LENGTH = 128
MAX_MESSAGE_LENGTH = 4000


class MemoryManager:
    def __init__(self, db_path: Union[str, Path] = ":memory:") -> None:
        self.storage = SQLiteStorage(db_path)

    def close(self) -> None:
        self.storage.close()

    def add_feedback(self, message: Dict[str, str]) -> List[Dict[str, object]]:
        self._validate_message(message)

        with self.storage.transaction():
            self.storage.save_feedback(message)

            memory_data = extract_memory(message)
            if memory_data is None:
                return []

            duplicate = self._find_duplicate(memory_data)
            if duplicate is not None:
                memory = self.storage.merge_memory(duplicate, memory_data)
            else:
                memory = self.storage.insert_memory(memory_data)

        return [memory.to_dict()]

    def get_context(self, profile_id: str, query: str, limit: int = 5) -> List[Dict[str, object]]:
        if limit <= 0:
            return []
        if not isinstance(profile_id, str) or not profile_id.strip():
            return []
        if not isinstance(query, str) or not query.strip():
            return []

        candidates = self.storage.list_memories(profile_id)
        return rank_memories(candidates, query, limit)

    def _find_duplicate(self, memory_data: Dict[str, object]) -> Optional[Memory]:
        candidates = self.storage.list_memories(str(memory_data["profile_id"]))
        incoming_keywords = list(memory_data["keywords"])

        for candidate in candidates:
            if candidate.type != memory_data["type"]:
                continue
            if candidate.normalized_content == memory_data["normalized_content"]:
                return candidate
            if token_overlap(candidate.keywords, incoming_keywords) >= 0.8:
                return candidate
        return None

    def _validate_message(self, message: Mapping[str, object]) -> None:
        if not isinstance(message, Mapping):
            raise ValueError("message must be a mapping")

        required = ["profile_id", "message", "created_at"]
        missing = [key for key in required if not message.get(key)]
        if missing:
            joined = ", ".join(missing)
            raise ValueError(f"missing required message fields: {joined}")

        self._validate_text_field(message, "profile_id", MAX_PROFILE_ID_LENGTH)
        self._validate_text_field(message, "message", MAX_MESSAGE_LENGTH)
        self._validate_text_field(message, "created_at", 64)

        if "session_id" in message and message["session_id"] is not None:
            self._validate_text_field(message, "session_id", MAX_SESSION_ID_LENGTH)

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

    def _validate_timestamp(self, value: str) -> None:
        normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
        try:
            datetime.fromisoformat(normalized)
        except ValueError as exc:
            raise ValueError("created_at must be an ISO 8601 timestamp") from exc
