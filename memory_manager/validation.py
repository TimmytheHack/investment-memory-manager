import re
from collections.abc import Mapping
from datetime import datetime


MAX_PROFILE_ID_LENGTH = 128
MAX_SESSION_ID_LENGTH = 128
MAX_MESSAGE_LENGTH = 4000
IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


def validate_message(message: Mapping[str, object]) -> None:
    if not isinstance(message, Mapping):
        raise ValueError("message must be a mapping")

    required = ["profile_id", "message", "created_at"]
    missing = [key for key in required if not message.get(key)]
    if missing:
        joined = ", ".join(missing)
        raise ValueError(f"missing required message fields: {joined}")

    validate_text_field(message, "profile_id", MAX_PROFILE_ID_LENGTH)
    validate_identifier(str(message["profile_id"]), "profile_id")
    validate_text_field(message, "message", MAX_MESSAGE_LENGTH)
    validate_text_field(message, "created_at", 64)

    if "session_id" in message and message["session_id"] is not None:
        validate_text_field(message, "session_id", MAX_SESSION_ID_LENGTH)
        validate_identifier(str(message["session_id"]), "session_id")

    validate_timestamp(str(message["created_at"]))


def validate_text_field(message: Mapping[str, object], field: str, max_length: int) -> None:
    value = message[field]
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")
    if not value.strip():
        raise ValueError(f"{field} must not be empty")
    if len(value) > max_length:
        raise ValueError(f"{field} exceeds max length {max_length}")


def validate_identifier(value: str, field: str) -> None:
    if not IDENTIFIER_PATTERN.fullmatch(value):
        raise ValueError(f"{field} may only contain letters, numbers, underscores, and hyphens")


def validate_timestamp(value: str) -> None:
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError("created_at must be an ISO 8601 timestamp") from exc
