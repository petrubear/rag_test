from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Document:
    filename: str
    filepath: str
    page_count: int
    id: int | None = None
    ingested_at: datetime | None = None


@dataclass
class Chunk:
    content: str
    page_number: int
    chunk_index: int
    document_id: int | None = None
    embedding: list[float] = field(default_factory=list)
    id: int | None = None
    created_at: datetime | None = None


@dataclass
class QueryResult:
    answer: str
    source_chunks: list[Chunk] = field(default_factory=list)
