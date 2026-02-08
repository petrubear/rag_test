from __future__ import annotations

from rag.adapters.lmstudio_embedding import LMStudioEmbedding
from rag.adapters.lmstudio_llm import LMStudioLLM
from rag.adapters.pdf_parser import PdfParser
from rag.adapters.pgvector_store import PgVectorStore
from rag.application.ingest import IngestDocumentUseCase
from rag.application.query import QueryKnowledgeBaseUseCase
from rag.infrastructure.config import Config


def create_ingest_use_case(cfg: Config) -> IngestDocumentUseCase:
    return IngestDocumentUseCase(
        parser=PdfParser(),
        embedder=LMStudioEmbedding(cfg.lmstudio_url, cfg.embedding_model),
        store=PgVectorStore(cfg.db_url, cfg.embedding_dim),
        chunk_size=cfg.chunk_size,
        chunk_overlap=cfg.chunk_overlap,
    )


def create_query_use_case(cfg: Config) -> QueryKnowledgeBaseUseCase:
    return QueryKnowledgeBaseUseCase(
        embedder=LMStudioEmbedding(cfg.lmstudio_url, cfg.embedding_model),
        store=PgVectorStore(cfg.db_url, cfg.embedding_dim),
        llm=LMStudioLLM(cfg.lmstudio_url, cfg.chat_model),
        top_k=cfg.search_top_k,
    )
