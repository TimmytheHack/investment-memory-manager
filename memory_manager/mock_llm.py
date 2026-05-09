from typing import Dict, List

from .extractor import extract_memories


class MockLLMExtractor:
    """Deterministic stand-in for a future LLM extractor.

    This class intentionally does not call external APIs. It exists to show the
    seam where a real LLM extractor could be plugged in while tests stay local.
    """

    def extract(self, message: Dict[str, str]) -> List[Dict[str, object]]:
        return extract_memories(message)
