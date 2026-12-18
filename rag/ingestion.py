from pathlib import Path

from sqlalchemy import select, delete

from database import SessionLocal
from models.document import Document
from models.document_chunk import DocumentChunk
from rag.chunking import chunk_document
from rag.embeddings import EmbeddingModel


KNOWLEDGE_DIRECTORY = (
    Path(__file__).resolve().parent.parent / "knowledge"
)


def ingest_document(
    file_path: Path,
    embedding_model: EmbeddingModel
) -> int:

    text = file_path.read_text(encoding="utf-8")

    chunks = chunk_document(text)

    if not chunks:
        raise ValueError(f"No content found in {file_path.name}")

    title = next(
        (
            line[2:].strip()
            for line in text.splitlines()
            if line.startswith("# ")
        ),
        file_path.stem
    )

    embeddings = embedding_model.embed_batch(chunks)

    with SessionLocal.begin() as session:

        document = session.scalar(
            select(Document).where(
                Document.source == file_path.name
            )
        )

        if document is None:
            document = Document(
                title=title,
                source=file_path.name
            )

            session.add(document)
            session.flush()

        else:
            document.title = title

            session.execute(
                delete(DocumentChunk).where(
                    DocumentChunk.document_id == document.id
                )
            )

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings, strict=True)
        ):
            session.add(
                DocumentChunk(
                    document_id=document.id,
                    chunk_index=index,
                    content=chunk,
                    embedding=embedding
                )
            )

    return len(chunks)


def ingest_knowledge_base():
    files = sorted(KNOWLEDGE_DIRECTORY.glob("*.md"))

    if not files:
        print("No knowledge documents found.")
        return

    embedding_model = EmbeddingModel()

    total_chunks = 0

    for file_path in files:
        chunk_count = ingest_document(
            file_path,
            embedding_model
        )

        total_chunks += chunk_count

        print(
            f"Ingested {file_path.name}: "
            f"{chunk_count} chunks"
        )

    print(f"\nTotal documents: {len(files)}")
    print(f"Total chunks: {total_chunks}")


if __name__ == "__main__":
    ingest_knowledge_base()