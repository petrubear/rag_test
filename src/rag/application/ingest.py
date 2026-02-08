from __future__ import annotations

import os

from rag.domain.models import Chunk, Document
from rag.ports.document_parser import DocumentParser
from rag.ports.embedding_provider import EmbeddingProvider
from rag.ports.vector_store import VectorStore


class IngestDocumentUseCase:
    def __init__(
        self,
        parser: DocumentParser,
        embedder: EmbeddingProvider,
        store: VectorStore,
        chunk_size: int,
        chunk_overlap: int,
    ) -> None:
        self._parser = parser
        self._embedder = embedder
        self._store = store
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def execute(self, filepath: str) -> Document:
        self._store.init_schema()

        pages = self._parser.parse_by_pages(filepath)
        if not pages:
            raise ValueError(f"No text extracted from {filepath}")

        document = Document(
            filename=os.path.basename(filepath),
            filepath=os.path.abspath(filepath),
            page_count=len(pages),
        )
        document = self._store.save_document(document)

        chunks = self._build_chunks(pages, document.id)

        # Embed in batches of 32
        batch_size = 32
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            texts = [c.content for c in batch]
            embeddings = self._embedder.embed(texts)
            for chunk, emb in zip(batch, embeddings):
                chunk.embedding = emb

        self._store.save_chunks(chunks)
        return document

    def _build_chunks(
        self, pages: list[tuple[int, str]], document_id: int
    ) -> list[Chunk]:
        chunks: list[Chunk] = []
        idx = 0
        for page_num, text in pages:
            start = 0
            while start < len(text):
                end = start + self._chunk_size
                content = text[start:end].strip()
                if content:
                    chunks.append(
                        Chunk(
                            content=content,
                            page_number=page_num,
                            chunk_index=idx,
                            document_id=document_id,
                        )
                    )
                    idx += 1
                step = self._chunk_size - self._chunk_overlap
                start += max(step, 1)
        return chunks
