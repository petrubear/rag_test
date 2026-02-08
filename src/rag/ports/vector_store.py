from __future__ import annotations

from typing import Protocol

from rag.domain.models import Chunk, Document


class VectorStore(Protocol):
    def init_schema(self) -> None:
        """Create tables and extensions if they don't exist."""
        ...

    def save_document(self, document: Document) -> Document:
        """Persist a document record and return it with its assigned id."""
        ...

    def save_chunks(self, chunks: list[Chunk]) -> None:
        """Persist a batch of chunks with their embeddings."""
        ...

    def search_similar(self, embedding: list[float], top_k: int) -> list[Chunk]:
        """Return the top_k most similar chunks by cosine similarity."""
        ...
