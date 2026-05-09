import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Union
from uuid import uuid4

from .models import MEMORY_STATUS_ACTIVE, MEMORY_STATUS_EXPIRED, Memory


class SQLiteStorage:
    def __init__(self, db_path: Union[str, Path] = ":memory:") -> None:
        self.db_path = str(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._transaction_depth = 0
        self._init_schema()

    def close(self) -> None:
        self.conn.close()

    @contextmanager
    def transaction(self) -> Iterator[None]:
        self._transaction_depth += 1
        try:
            if self._transaction_depth == 1:
                with self.conn:
                    yield
            else:
                yield
        finally:
            self._transaction_depth -= 1

    def _commit_if_needed(self) -> None:
        if self._transaction_depth == 0:
            self.conn.commit()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS feedback_messages (
                id TEXT PRIMARY KEY,
                profile_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                stored_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS memories (
                id TEXT PRIMARY KEY,
                profile_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                type TEXT NOT NULL,
                content TEXT NOT NULL,
                source_message TEXT NOT NULL,
                entities_json TEXT NOT NULL,
                keywords_json TEXT NOT NULL,
                normalized_content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                importance REAL NOT NULL,
                hit_count INTEGER NOT NULL,
                expires_at TEXT,
                status TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_memories_profile_status
            ON memories(profile_id, status);

            CREATE INDEX IF NOT EXISTS idx_memories_dedupe
            ON memories(profile_id, type, normalized_content);
            """
        )
        self._ensure_column("memories", "expires_at", "TEXT")
        self.conn.commit()

    def _ensure_column(self, table: str, column: str, definition: str) -> None:
        rows = self.conn.execute(f"PRAGMA table_info({table})").fetchall()
        if column not in {row["name"] for row in rows}:
            self.conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

    def save_feedback(self, message: Dict[str, str]) -> str:
        feedback_id = f"fb_{uuid4().hex}"
        self.conn.execute(
            """
            INSERT INTO feedback_messages (
                id, profile_id, session_id, message, created_at, stored_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                feedback_id,
                message["profile_id"],
                message.get("session_id", ""),
                message["message"],
                message["created_at"],
                message["created_at"],
            ),
        )
        self._commit_if_needed()
        return feedback_id

    def insert_memory(self, memory_data: Dict[str, Any]) -> Memory:
        memory = Memory(id=f"mem_{uuid4().hex}", **memory_data)
        self.conn.execute(
            """
            INSERT INTO memories (
                id, profile_id, session_id, type, content, source_message,
                entities_json, keywords_json, normalized_content,
                created_at, updated_at, importance, hit_count, expires_at, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                memory.id,
                memory.profile_id,
                memory.session_id,
                memory.type,
                memory.content,
                memory.source_message,
                json.dumps(memory.entities, ensure_ascii=False),
                json.dumps(memory.keywords, ensure_ascii=False),
                memory.normalized_content,
                memory.created_at,
                memory.updated_at,
                memory.importance,
                memory.hit_count,
                memory.expires_at,
                memory.status,
            ),
        )
        self._commit_if_needed()
        return memory

    def merge_memory(self, existing: Memory, incoming: Dict[str, Any]) -> Memory:
        keywords = sorted(set(existing.keywords) | set(incoming["keywords"]))
        entities = sorted(set(existing.entities) | set(incoming["entities"]))
        importance = min(1.0, max(existing.importance, float(incoming["importance"])) + 0.05)
        hit_count = existing.hit_count + 1

        self.conn.execute(
            """
            UPDATE memories
            SET updated_at = ?,
                source_message = ?,
                keywords_json = ?,
                entities_json = ?,
                importance = ?,
                hit_count = ?
            WHERE id = ?
            """,
            (
                incoming["updated_at"],
                incoming["source_message"],
                json.dumps(keywords, ensure_ascii=False),
                json.dumps(entities, ensure_ascii=False),
                importance,
                hit_count,
                existing.id,
            ),
        )
        self._commit_if_needed()
        return self.get_memory(existing.id)

    def update_memory_status(self, memory_id: str, status: str, updated_at: str) -> Memory:
        self.conn.execute(
            """
            UPDATE memories
            SET status = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (status, updated_at, memory_id),
        )
        self._commit_if_needed()
        return self.get_memory(memory_id)

    def expire_memories(self, now: str) -> int:
        cursor = self.conn.execute(
            """
            UPDATE memories
            SET status = ?,
                updated_at = ?
            WHERE status = ?
              AND expires_at IS NOT NULL
              AND expires_at <= ?
            """,
            (MEMORY_STATUS_EXPIRED, now, MEMORY_STATUS_ACTIVE, now),
        )
        self._commit_if_needed()
        return int(cursor.rowcount)

    def get_memory(self, memory_id: str) -> Memory:
        row = self.conn.execute("SELECT * FROM memories WHERE id = ?", (memory_id,)).fetchone()
        if row is None:
            raise KeyError(f"memory not found: {memory_id}")
        return self._row_to_memory(row)

    def list_memories(
        self,
        profile_id: str,
        status: Optional[str] = MEMORY_STATUS_ACTIVE,
        memory_type: Optional[str] = None,
    ) -> List[Memory]:
        clauses = ["profile_id = ?"]
        params = [profile_id]

        if status is not None:
            clauses.append("status = ?")
            params.append(status)
        if memory_type is not None:
            clauses.append("type = ?")
            params.append(memory_type)

        query = f"SELECT * FROM memories WHERE {' AND '.join(clauses)}"
        rows = self.conn.execute(query, params).fetchall()
        return [self._row_to_memory(row) for row in rows]

    def count_feedback(self) -> int:
        row = self.conn.execute("SELECT COUNT(*) AS count FROM feedback_messages").fetchone()
        return int(row["count"])

    def _row_to_memory(self, row: sqlite3.Row) -> Memory:
        return Memory(
            id=row["id"],
            profile_id=row["profile_id"],
            session_id=row["session_id"],
            type=row["type"],
            content=row["content"],
            source_message=row["source_message"],
            entities=self._decode_json_list(row["entities_json"]),
            keywords=self._decode_json_list(row["keywords_json"]),
            normalized_content=row["normalized_content"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            importance=float(row["importance"]),
            hit_count=int(row["hit_count"]),
            expires_at=row["expires_at"],
            status=row["status"],
        )

    def _decode_json_list(self, value: str) -> List[str]:
        try:
            decoded = json.loads(value)
        except json.JSONDecodeError:
            return []
        if not isinstance(decoded, list):
            return []
        return [str(item) for item in decoded]
