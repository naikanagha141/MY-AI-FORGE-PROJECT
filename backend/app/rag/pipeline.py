"""Permission-aware RAG chunker, prompt-injection defense, and pgvector retriever."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.extended import Document, DocumentChunk
from app.rag.chunker import build_safe_rag_prompt, chunk_text


async def retrieve_authorized_chunks(
    session: AsyncSession,
    *,
    organization_id: UUID,
    project_id: UUID,
    query_embedding: list[float] | None,
    allowed_permissions: set[str],
    top_k: int = 5,
) -> list[dict[str, str]]:
    """Permission-filtered retrieval enforcing organization_id + project_id + ACL before ranking."""
    stmt = (
        select(DocumentChunk, Document.title)
        .join(Document, DocumentChunk.document_id == Document.id)
        .where(
            DocumentChunk.organization_id == organization_id,
            DocumentChunk.project_id == project_id,
            Document.required_permission.in_(allowed_permissions),
        )
    )
    if query_embedding is not None:
        stmt = stmt.order_by(DocumentChunk.embedding.cosine_distance(query_embedding))
    else:
        stmt = stmt.order_by(DocumentChunk.chunk_index.asc())

    rows = (await session.execute(stmt.limit(top_k))).all()
    return [
        {
            "document_id": str(chunk.document_id),
            "source": f"{doc_title}#chunk-{chunk.chunk_index}",
            "content": chunk.content,
        }
        for chunk, doc_title in rows
    ]
