from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    db_url: str
    lmstudio_url: str
    chat_model: str
    embedding_model: str
    embedding_dim: int
    chunk_size: int
    chunk_overlap: int
    search_top_k: int


def load_config() -> Config:
    load_dotenv()
    return Config(
        db_url=os.getenv("RAG_DB_URL", "postgresql://rag:rag@localhost:5432/rag_test"),
        lmstudio_url=os.getenv("RAG_LMSTUDIO_URL", "http://127.0.0.1:1234"),
        chat_model=os.getenv("RAG_CHAT_MODEL", "openai/gpt-oss-20b"),
        embedding_model=os.getenv("RAG_EMBEDDING_MODEL", ""),
        embedding_dim=int(os.getenv("RAG_EMBEDDING_DIM", "768")),
        chunk_size=int(os.getenv("RAG_CHUNK_SIZE", "1000")),
        chunk_overlap=int(os.getenv("RAG_CHUNK_OVERLAP", "200")),
        search_top_k=int(os.getenv("RAG_SEARCH_TOP_K", "5")),
    )
