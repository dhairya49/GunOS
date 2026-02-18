import uuid
from typing import Any, List, Tuple

from gun_os.config.settings import settings
from gun_os.memory.base import EmbeddingProvider, MemoryStore, VectorStore


class InMemoryVectorStore(VectorStore):
    def __init__(self) -> None:
        self.items: dict[str, List[float]] = {}

    def upsert(self, items: List[Tuple[str, List[float]]]) -> None:
        for item_id, embedding in items:
            self.items[item_id] = embedding

    def query(self, embedding: List[float], top_k: int = 5) -> List[Tuple[str, float]]:
        # Simple dot product similarity; replace with FAISS/Chroma in production
        def dot(a: List[float], b: List[float]) -> float:
            return sum(x * y for x, y in zip(a, b))

        scores = [(item_id, dot(vec, embedding)) for item_id, vec in self.items.items()]
        return sorted(scores, key=lambda x: x[1], reverse=True)[:top_k]


class PlaceholderEmbeddingProvider(EmbeddingProvider):
    def embed(self, texts: List[str]) -> List[List[float]]:
        # Returns deterministic fake embeddings based on length; swap with real model
        return [[float(len(t))] for t in texts]


class VectorMemory(MemoryStore):
    def __init__(self, store: VectorStore | None = None, embedder: EmbeddingProvider | None = None) -> None:
        self.store = store or InMemoryVectorStore()
        self.embedder = embedder or PlaceholderEmbeddingProvider()
        self.meta: dict[str, dict[str, Any]] = {}

    def add_event(self, text: str, metadata: dict[str, Any] | None = None) -> None:
        embedding = self.embedder.embed([text])[0]
        item_id = str(uuid.uuid4())
        self.store.upsert([(item_id, embedding)])
        self.meta[item_id] = {'text': text, 'metadata': metadata or {}}

    def recall(self, query: str, top_k: int = 5) -> List[dict[str, Any]]:
        embedding = self.embedder.embed([query])[0]
        ids_scores = self.store.query(embedding, top_k=top_k)
        results: List[dict[str, Any]] = []
        for item_id, score in ids_scores:
            payload = self.meta.get(item_id, {}).copy()
            payload['score'] = score
            results.append(payload)
        return results
