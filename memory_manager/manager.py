from pathlib import Path
from typing import Dict, List, Optional, Union

from .conflicts import supersede_conflicting_preferences
from .extractor import extract_memories, token_overlap
from .lifecycle import expire_memories
from .models import Memory
from .retrieval import rank_memories
from .storage import SQLiteStorage
from .validation import validate_message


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
        validate_message(message)

        with self.storage.transaction():
            self.storage.save_feedback(message)

            memory_items = extract_memories(message)
            if not memory_items:
                return []

            changed = []
            for memory_data in memory_items:
                supersede_conflicting_preferences(self.storage, memory_data)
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
        return expire_memories(self.storage, now)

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
