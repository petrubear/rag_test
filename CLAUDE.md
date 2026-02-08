# CLAUDE.md

## Project Overview

RAG CLI tool — ingest PDFs into PostgreSQL/pgvector and query them via a local LLM (LMStudio). Hexagonal architecture in Python.

## Commands

- `rag ingest <pdf>` — parse PDF, chunk, embed, store in DB
- `rag query "<question>"` — embed question, cosine similarity search, LLM answer

## Tech Stack

- Python 3.12+, click, PyMuPDF, psycopg3, pgvector, httpx, python-dotenv
- PostgreSQL with pgvector extension at `postgresql://rag:rag@localhost:5432/rag_test`
- LMStudio local server at `http://127.0.0.1:1234`
  - Chat model: `openai/gpt-oss-20b`
  - Embedding model: `text-embedding-nomic-embed-text-v1.5` (768 dims)

## Architecture

Hexagonal (ports & adapters), all under `src/rag/`:

- **domain/models.py** — `Document`, `Chunk`, `QueryResult` dataclasses. No external deps.
- **ports/** — `typing.Protocol` interfaces: `DocumentParser`, `EmbeddingProvider`, `VectorStore`, `LLMProvider`
- **adapters/** — implementations: `PdfParser` (PyMuPDF), `LMStudioEmbedding`, `LMStudioLLM` (httpx), `PgVectorStore` (psycopg3)
- **application/** — use cases: `IngestDocumentUseCase`, `QueryKnowledgeBaseUseCase`
- **infrastructure/** — `cli.py` (Click entry point), `config.py` (env vars via dotenv), `container.py` (wiring)

## Database

Two tables in `rag_test` database:

- **documents** — id, filename, filepath, page_count, ingested_at
- **chunks** — id, document_id (FK), content, page_number, chunk_index, embedding vector(768), created_at
- Index: `idx_chunks_document_id` on chunks(document_id)
- Schema SQL in `db/init.sql`. App also auto-creates tables via `init_schema()` on each run.
- pgvector extension must be installed by a superuser (user `rag` cannot do it).

## Configuration

All via env vars in `.env` (loaded by python-dotenv). Key settings:

- `RAG_DB_URL`, `RAG_LMSTUDIO_URL`, `RAG_CHAT_MODEL`, `RAG_EMBEDDING_MODEL`
- `RAG_EMBEDDING_DIM` (768), `RAG_CHUNK_SIZE` (1000), `RAG_CHUNK_OVERLAP` (200), `RAG_SEARCH_TOP_K` (5)

## Development

```bash
source .venv/bin/activate
pip install -e .
```

Entry point registered in `pyproject.toml` as `rag = "rag.infrastructure.cli:cli"`.

## Chunking

Page-aware chunking: 1000 chars per chunk, 200 char overlap. Chunks do not cross page boundaries. Embeddings generated in batches of 32.

## Key Design Decisions

- All LLM/embedding calls go to local LMStudio — no remote API keys needed.
- Cosine similarity search via pgvector `<=>` operator.
- Query use case injects retrieved chunks into system prompt, instructing the LLM to cite page numbers.
- Adapter constructors take config values directly; `container.py` handles wiring.
