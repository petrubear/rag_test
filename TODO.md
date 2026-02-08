# TODO — RAG CLI Roadmap

Each milestone is a self-contained improvement. Complete them in order or pick what matters most.

---

## Milestone 1: Smarter Chunking

Replace naive fixed-character chunking with semantic-aware splitting.

- [ ] Split on sentence boundaries (using regex or a sentence tokenizer)
- [ ] Respect paragraph breaks as natural chunk boundaries
- [ ] Detect and preserve section headers — attach them as metadata to child chunks
- [ ] Add chunk deduplication at query time (skip chunks with high content overlap)
- [ ] Write tests for chunking edge cases (short pages, tables, bullet lists)

---

## Milestone 2: Multiple File Formats

Add parsers for common document types beyond PDF.

- [ ] Create a `PlainTextParser` adapter for `.txt` files
- [ ] Create a `MarkdownParser` adapter for `.md` files
- [ ] Create a `DocxParser` adapter using `python-docx` for Word documents
- [ ] Create an `HtmlParser` adapter using `beautifulsoup4` for HTML files
- [ ] Add format detection in the CLI (dispatch to the right parser by file extension)
- [ ] Support ingesting a directory of mixed files with `rag ingest ./docs/`

---

## Milestone 3: Metadata Filtering

Let users scope queries to specific documents, date ranges, or tags.

- [ ] Add a `tags` column (text array) and `source_type` column to `documents` table
- [ ] Store original file format, ingest date, and user-provided tags
- [ ] Add `--tag`, `--file`, and `--after`/`--before` flags to `rag query`
- [ ] Apply SQL WHERE filters before cosine similarity search
- [ ] Add a `rag list` command to show ingested documents with metadata
- [ ] Add a `rag delete <doc_id>` command to remove a document and its chunks

---

## Milestone 4: Hybrid Search

Combine vector similarity with keyword search for better retrieval.

- [ ] Add a `tsvector` column to `chunks` and build a GIN index for full-text search
- [ ] Implement BM25-style keyword search using PostgreSQL `ts_rank`
- [ ] Combine vector and keyword scores using Reciprocal Rank Fusion (RRF)
- [ ] Make the search strategy configurable (`vector`, `keyword`, `hybrid`)
- [ ] Add `--strategy` flag to `rag query`

---

## Milestone 5: Re-ranking

Add a second-pass re-ranker to improve retrieval precision.

- [ ] Add a `Reranker` port (protocol interface)
- [ ] Implement a cross-encoder re-ranker adapter (e.g. using a local model via LMStudio or sentence-transformers)
- [ ] Retrieve more candidates (top_k * 3) then re-rank down to top_k
- [ ] Add a simple LLM-based re-ranker as a fallback (ask the LLM to score relevance)
- [ ] Make re-ranking optional via `RAG_RERANK_ENABLED` env var

---

## Milestone 6: Streaming Responses

Stream LLM output to the terminal as it generates.

- [ ] Update `LLMProvider` port to support a `generate_stream()` method
- [ ] Implement SSE streaming in `LMStudioLLM` using httpx streaming
- [ ] Print tokens to stdout as they arrive in the `query` command
- [ ] Keep the non-streaming path as a fallback

---

## Milestone 7: Conversation Memory

Support multi-turn follow-up questions.

- [ ] Create a `conversations` table (id, created_at) and `messages` table (conversation_id, role, content)
- [ ] Add a `rag chat` command that enters an interactive loop
- [ ] Include recent conversation history in the LLM prompt
- [ ] Add `--conversation` flag to `rag query` to continue a previous session
- [ ] Implement context window management (truncate old messages when history grows large)

---

## Milestone 8: Evaluation & Observability

Measure retrieval quality and trace what's happening.

- [ ] Log each query: question, retrieved chunk IDs, similarity scores, latency
- [ ] Add a `rag eval` command that runs a set of question/expected-answer pairs from a YAML file
- [ ] Report retrieval metrics: hit rate, MRR (Mean Reciprocal Rank)
- [ ] Report generation metrics: answer relevance score (LLM-as-judge)
- [ ] Add `--verbose` flag to `rag query` to show similarity scores and chunk details

---

## Milestone 9: Performance & Scaling

Optimize for larger document collections.

- [ ] Add an IVFFlat or HNSW index on the embedding column for faster search
- [ ] Implement async embedding calls (batch parallelism with httpx.AsyncClient)
- [ ] Add connection pooling for PostgreSQL (psycopg_pool)
- [ ] Add a progress bar during ingestion (click.progressbar or rich)
- [ ] Benchmark: measure query latency at 1k, 10k, 100k chunks

---

## Milestone 10: Configuration & Packaging

Make the tool easier to distribute and configure.

- [ ] Add a `rag init` command that creates the DB schema and validates the LMStudio connection
- [ ] Add a `rag config` command to display current settings
- [ ] Support a `rag.toml` config file as an alternative to env vars
- [ ] Add `--db-url` and `--lmstudio-url` global CLI flags for one-off overrides
- [ ] Publish to PyPI or provide a Dockerfile for easy deployment
