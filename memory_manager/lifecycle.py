from .storage import SQLiteStorage
from .validation import validate_timestamp


def expire_memories(storage: SQLiteStorage, now: str) -> int:
    validate_timestamp(now)
    return storage.expire_memories(now)
