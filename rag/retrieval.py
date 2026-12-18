from functools import lru_cache

from sqlalchemy import select

from database import SessionLocal
from models.document import Document
from models.document_chunk import DocumentChunk
from rag.embeddings import EmbeddingModel


@lru_cache(maxsize=1)
def get_embedding_model() -> EmbeddingModel:
    return EmbeddingModel()


def search_knowledge(
    query: str,
    top_k: int = 3,
    min_similarity: float = 0.3
) -> list[dict]:

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty.")

    if not 1 <= top_k <= 10:
        raise ValueError("Top K must be between 1 and 10.")

    if not 0 <= min_similarity <= 1:
        raise ValueError(
            "Minimum similarity must be between 0 and 1."
        )

    embedding_model = get_embedding_model()
    query_embedding = embedding_model.embed(query)

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    similarity = 1 - distance

    with SessionLocal() as session:

        statement = (
            select(
                Document.title,
                Document.source,
                DocumentChunk.chunk_index,
                DocumentChunk.content,
                similarity.label("similarity")
            )
            .select_from(DocumentChunk)
            .join(
                Document,
                DocumentChunk.document_id == Document.id
            )
            .where(similarity >= min_similarity)
            .order_by(distance)
            .limit(top_k)
        )

        results = session.execute(statement).all()

        return [
            {
                "title": row.title,
                "source": row.source,
                "chunk_index": row.chunk_index,
                "content": row.content,
                "similarity": round(float(row.similarity), 4)
            }
            for row in results
        ]