from abc import ABC, abstractmethod
from typing import Any, Iterable, List, Tuple


class VectorStore(ABC):
    @abstractmethod
    def upsert(self, items: List[Tuple[str, List[float]]]) -> None:
        """Insert or update items. Each item is (id, embedding)."""

    @abstractmethod
    def query(self, embedding: List[float], top_k: int = 5) -> List[Tuple[str, float]]:
        """Return list of (id, score)."""


class EmbeddingProvider(ABC):
    @abstractmethod
    def embed(self, texts: Iterable[str]) -> List[List[float]]:
        """Return embeddings for texts."""


class MemoryStore(ABC):
    @abstractmethod
    def add_event(self, text: str, metadata: dict[str, Any] | None = None) -> None:
        ...

    @abstractmethod
    def recall(self, query: str, top_k: int = 5) -> List[dict[str, Any]]:
        ...
