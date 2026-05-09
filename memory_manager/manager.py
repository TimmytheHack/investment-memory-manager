from pathlib import Path
from typing import Dict, List, Optional, Union

from .extractor import extract_memory, token_overlap
from .models import Memory
from .retrieval import rank_memories
from .storage import SQLiteStorage


class MemoryManager:
    def __init__(self, db_path: Union[str, Path] = ":memory:") -> None:
        self.storage = SQLiteStorage(db_path)

    def close(self) -> None:
        self.storage.close()

    def add_feedback(self, message: Dict[str, str]) -> List[Dict[str, object]]:
        self._validate_message(message)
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

    def _validate_message(self, message: Dict[str, str]) -> None:
        required = ["profile_id", "message", "created_at"]
        missing = [key for key in required if not message.get(key)]
        if missing:
            joined = ", ".join(missing)
            raise ValueError(f"missing required message fields: {joined}")
