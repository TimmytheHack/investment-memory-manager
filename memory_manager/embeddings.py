import hashlib
import math
from typing import List

from .extractor import extract_keywords


def mock_embed(text: str, dimensions: int = 16) -> List[float]:
    """Return a deterministic local embedding-like vector.

    This is not a semantic embedding model. It is a tiny, dependency-free seam
    for tests and future replacement with a real embedding provider.
    """

    if dimensions <= 0:
        raise ValueError("dimensions must be positive")

    vector = [0.0] * dimensions
    for keyword in extract_keywords(text):
        digest = hashlib.sha256(keyword.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        vector[index] += 1.0

    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        return vector
    return [round(value / norm, 6) for value in vector]


def cosine_similarity(left: List[float], right: List[float]) -> float:
    if len(left) != len(right):
        raise ValueError("vectors must have the same dimensions")

    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0

    dot = sum(left_value * right_value for left_value, right_value in zip(left, right))
    return round(dot / (left_norm * right_norm), 6)
