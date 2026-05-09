from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional


MEMORY_PROJECT_ACTION = "project_action"
MEMORY_LONG_TERM_PREFERENCE = "long_term_preference"
MEMORY_PROJECT_NEGATIVE_FEEDBACK = "project_negative_feedback"

MEMORY_STATUS_ACTIVE = "active"
MEMORY_STATUS_SUPERSEDED = "superseded"
MEMORY_STATUS_EXPIRED = "expired"


TYPE_WEIGHTS = {
    MEMORY_LONG_TERM_PREFERENCE: 1.2,
    MEMORY_PROJECT_NEGATIVE_FEEDBACK: 1.1,
    MEMORY_PROJECT_ACTION: 1.0,
}


@dataclass
class Memory:
    id: str
    profile_id: str
    session_id: str
    type: str
    content: str
    source_message: str
    entities: List[str]
    keywords: List[str]
    normalized_content: str
    created_at: str
    updated_at: str
    importance: float
    hit_count: int
    expires_at: Optional[str] = None
    status: str = MEMORY_STATUS_ACTIVE

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data.pop("normalized_content", None)
        return data
