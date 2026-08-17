"""Abstract memory context contract for future persistence backends."""

from typing import Protocol


class MemoryBackend(Protocol):
    """Simple interface for a future MongoDB/ChromaDB-backed memory store."""

    def load(self, conversation_id: str) -> dict:
        ...

    def save(self, conversation_id: str, state: dict) -> None:
        ...
