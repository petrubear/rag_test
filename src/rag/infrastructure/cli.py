from __future__ import annotations

import click

from rag.infrastructure.config import load_config
from rag.infrastructure.container import create_ingest_use_case, create_query_use_case


@click.group()
def cli() -> None:
    """RAG CLI — ingest PDFs and query your knowledge base."""


@cli.command()
@click.argument("pdf_path", type=click.Path(exists=True))
def ingest(pdf_path: str) -> None:
    """Parse a PDF, generate embeddings, and store in the vector database."""
    cfg = load_config()
    use_case = create_ingest_use_case(cfg)

    click.echo(f"Ingesting: {pdf_path}")
    doc = use_case.execute(pdf_path)
    click.echo(
        f"Done — document id={doc.id}, "
        f"{doc.page_count} pages, "
        f"stored as '{doc.filename}'"
    )


@cli.command()
@click.argument("question")
def query(question: str) -> None:
    """Ask a question against your ingested documents."""
    cfg = load_config()
    use_case = create_query_use_case(cfg)

    click.echo(f"Querying: {question}\n")
    result = use_case.execute(question)

    click.echo(result.answer)

    if result.source_chunks:
        click.echo("\n--- Sources ---")
        for c in result.source_chunks:
            click.echo(f"  [Page {c.page_number}] chunk #{c.chunk_index}")
