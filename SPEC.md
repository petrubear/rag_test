# RAG CLI Application

A Python CLI tool using hexagonal architecture for Retrieval-Augmented Generation.

## Commands

- **`rag ingest <pdf>`** — Parses a PDF, chunks text, generates embeddings via local LMStudio, stores in PostgreSQL/pgvector.
- **`rag query "<question>"`** — Embeds the question, finds similar chunks via cosine similarity, sends context + question to LLM for an answer.

## Architecture

Hexagonal (ports & adapters):

- **Domain** — Pure dataclasses (`Document`, `Chunk`, `QueryResult`), no external dependencies.
- **Ports** — `typing.Protocol` interfaces (`DocumentParser`, `EmbeddingProvider`, `VectorStore`, `LLMProvider`).
- **Adapters** — Concrete implementations (PyMuPDF, LMStudio HTTP, psycopg3/pgvector).
- **Application** — Use cases (`IngestDocumentUseCase`, `QueryKnowledgeBaseUseCase`).
- **Infrastructure** — CLI (Click), configuration (env vars), dependency wiring.

## Tech Stack

- Python 3.12+, PostgreSQL + pgvector, LMStudio (local)
- Libraries: click, PyMuPDF, psycopg3, pgvector, httpx, python-dotenv

## Configuration

All settings via environment variables (see `.env` for defaults).
