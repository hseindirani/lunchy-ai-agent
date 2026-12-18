import logging

from sentence_transformers import SentenceTransformer
from agent.exceptions import EmbeddingError


logger = logging.getLogger(__name__)


class EmbeddingModel:

    def __init__(self):
        try:
            self.model = SentenceTransformer(
                "sentence-transformers/all-MiniLM-L6-v2",
                device="cpu"
            )

        except Exception as error:
            logger.exception("Failed to load embedding model.")

            raise EmbeddingError(
                "Unable to load the embedding model."
            ) from error

    def embed(self, text: str) -> list[float]:
        try:
            embedding = self.model.encode(
                text,
                normalize_embeddings=True
            )

            return embedding.tolist()

        except Exception as error:
            logger.exception("Failed to generate embedding.")

            raise EmbeddingError(
                "Unable to generate an embedding."
            ) from error

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        try:
            embeddings = self.model.encode(
                texts,
                normalize_embeddings=True
            )

            return embeddings.tolist()

        except Exception as error:
            logger.exception("Failed to generate batch embeddings.")

            raise EmbeddingError(
                "Unable to generate batch embeddings."
            ) from error