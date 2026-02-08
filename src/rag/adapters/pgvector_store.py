from __future__ import annotations

import psycopg
from pgvector.psycopg import register_vector

from rag.domain.models import Chunk, Document


class PgVectorStore:
    def __init__(self, db_url: str, embedding_dim: int) -> None:
        self._db_url = db_url
        self._embedding_dim = embedding_dim

    def _connect(self) -> psycopg.Connection:
        conn = psycopg.connect(self._db_url, autocommit=True)
        register_vector(conn)
        return conn

    def init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id          SERIAL PRIMARY KEY,
                    filename    TEXT NOT NULL,
                    filepath    TEXT NOT NULL,
                    page_count  INTEGER NOT NULL,
                    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
                )
            """)
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS chunks (
                    id          SERIAL PRIMARY KEY,
                    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    content     TEXT NOT NULL,
                    page_number INTEGER NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    embedding   vector({self._embedding_dim}),
                    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
                )
            """)
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_chunks_document_id ON chunks(document_id)"
            )

    def save_document(self, document: Document) -> Document:
        with self._connect() as conn:
            row = conn.execute(
                """
                INSERT INTO documents (filename, filepath, page_count)
                VALUES (%s, %s, %s)
                RETURNING id, ingested_at
                """,
                (document.filename, document.filepath, document.page_count),
            ).fetchone()
            document.id = row[0]
            document.ingested_at = row[1]
        return document

    def save_chunks(self, chunks: list[Chunk]) -> None:
        with self._connect() as conn:
            with conn.cursor() as cur:
                for chunk in chunks:
                    cur.execute(
                        """
                        INSERT INTO chunks (document_id, content, page_number, chunk_index, embedding)
                        VALUES (%s, %s, %s, %s, %s::vector)
                        """,
                        (
                            chunk.document_id,
                            chunk.content,
                            chunk.page_number,
                            chunk.chunk_index,
                            str(chunk.embedding),
                        ),
                    )

    def search_similar(self, embedding: list[float], top_k: int) -> list[Chunk]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, document_id, content, page_number, chunk_index, created_at
                FROM chunks
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (str(embedding), top_k),
            ).fetchall()
        return [
            Chunk(
                id=r[0],
                document_id=r[1],
                content=r[2],
                page_number=r[3],
                chunk_index=r[4],
                created_at=r[5],
            )
            for r in rows
        ]
