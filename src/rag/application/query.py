from __future__ import annotations

from rag.domain.models import QueryResult
from rag.ports.embedding_provider import EmbeddingProvider
from rag.ports.llm_provider import LLMProvider
from rag.ports.vector_store import VectorStore

SYSTEM_PROMPT = """\
You are a helpful assistant that answers questions based on the provided context.
Use ONLY the context below to answer. If the context does not contain enough
information, say so. Cite the page numbers where you found the information.

Context:
{context}
"""


class QueryKnowledgeBaseUseCase:
    def __init__(
        self,
        embedder: EmbeddingProvider,
        store: VectorStore,
        llm: LLMProvider,
        top_k: int,
    ) -> None:
        self._embedder = embedder
        self._store = store
        self._llm = llm
        self._top_k = top_k

    def execute(self, question: str) -> QueryResult:
        self._store.init_schema()

        q_embedding = self._embedder.embed([question])[0]
        chunks = self._store.search_similar(q_embedding, self._top_k)

        if not chunks:
            return QueryResult(answer="No relevant documents found.", source_chunks=[])

        context_parts = []
        for c in chunks:
            context_parts.append(f"[Page {c.page_number}]: {c.content}")
        context = "\n\n".join(context_parts)

        system = SYSTEM_PROMPT.format(context=context)
        answer = self._llm.generate(system, question)

        return QueryResult(answer=answer, source_chunks=chunks)
