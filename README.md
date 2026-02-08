# RAG CLI

A command-line Retrieval-Augmented Generation tool. Ingest PDFs into a PostgreSQL/pgvector database and query them using a local LLM via LMStudio.

Built with hexagonal architecture (ports & adapters).

## Prerequisites

- Python 3.12+
- PostgreSQL with [pgvector](https://github.com/pgvector/pgvector) extension installed
- [LMStudio](https://lmstudio.ai/) running locally with:
  - An embedding model loaded (e.g. `nomic-embed-text`, 768 dimensions)
  - A chat model loaded (e.g. `openai/gpt-oss-20b`)

## Setup

### 1. Database

Create a PostgreSQL database and user:

```sql
CREATE USER rag WITH PASSWORD 'rag';
CREATE DATABASE rag_test OWNER rag;
```

Install the pgvector extension (requires superuser):

```sql
\c rag_test
CREATE EXTENSION IF NOT EXISTS vector;
```

Initialize the schema:

```sql
\c rag_test
-- or run directly:
psql postgresql://rag:rag@localhost:5432/rag_test -f db/init.sql
```

The application also creates the schema automatically on first run if the tables don't exist yet (the extension must already be installed).

### 2. Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 3. Configuration

Copy or edit the `.env` file in the project root. All settings have defaults:

| Variable | Default | Description |
|---|---|---|
| `RAG_DB_URL` | `postgresql://rag:rag@localhost:5432/rag_test` | PostgreSQL connection string |
| `RAG_LMSTUDIO_URL` | `http://127.0.0.1:1234` | LMStudio server URL |
| `RAG_CHAT_MODEL` | `openai/gpt-oss-20b` | Chat model identifier |
| `RAG_EMBEDDING_MODEL` | *(empty = use loaded model)* | Embedding model identifier |
| `RAG_EMBEDDING_DIM` | `768` | Embedding vector dimensions |
| `RAG_CHUNK_SIZE` | `1000` | Characters per chunk |
| `RAG_CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `RAG_SEARCH_TOP_K` | `5` | Number of chunks returned per query |

### 4. Start LMStudio

Open LMStudio, load your embedding and chat models, and start the local server (default port 1234).

## Usage

### Ingest a PDF

```bash
rag ingest path/to/document.pdf
```

This will:
1. Extract text from each page of the PDF
2. Split text into chunks (1000 chars, 200 char overlap, page-aware)
3. Generate embeddings via LMStudio
4. Store the document and chunks in PostgreSQL

Example output:

```
Ingesting: path/to/document.pdf
Done — document id=1, 42 pages, stored as 'document.pdf'
```

### Query your documents

```bash
rag query "What are the main findings?"
```

This will:
1. Embed your question via LMStudio
2. Find the most similar chunks using cosine similarity
3. Send the matching context + your question to the chat model
4. Print the answer with source page references

Example output:

```
Querying: What are the main findings?

The main findings indicate that...

--- Sources ---
  [Page 12] chunk #45
  [Page 13] chunk #48
  [Page 27] chunk #102
```

### Help

```bash
rag --help
rag ingest --help
rag query --help
```

## Project Structure

```
src/rag/
├── domain/models.py              # Document, Chunk, QueryResult dataclasses
├── ports/                        # Protocol interfaces
│   ├── document_parser.py
│   ├── embedding_provider.py
│   ├── vector_store.py
│   └── llm_provider.py
├── adapters/                     # Concrete implementations
│   ├── pdf_parser.py             # PyMuPDF
│   ├── lmstudio_embedding.py     # LMStudio /v1/embeddings
│   ├── lmstudio_llm.py           # LMStudio /v1/chat/completions
│   └── pgvector_store.py         # PostgreSQL/pgvector
├── application/                  # Use cases
│   ├── ingest.py
│   └── query.py
└── infrastructure/               # CLI, config, wiring
    ├── cli.py
    ├── config.py
    └── container.py
```
