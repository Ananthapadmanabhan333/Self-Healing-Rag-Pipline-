import hashlib
from typing import List, Optional
from langchain_openai import OpenAIEmbeddings
from app.core.config import settings
from app.core.logging import logger

class EmbeddingService:
    def __init__(self):
        self.embeddings = None
        if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "mock_key":
            try:
                self.embeddings = OpenAIEmbeddings(
                    model=settings.EMBEDDING_MODEL,
                    openai_api_key=settings.OPENAI_API_KEY
                )
                logger.info(f"OpenAI Embeddings initialized with model '{settings.EMBEDDING_MODEL}'.")
            except Exception as e:
                logger.error("Failed to initialize OpenAI Embeddings client.", exc_info=True)

    def get_embedding(self, text: str) -> List[float]:
        """
        Generates dense vector embeddings. Falls back to deterministic local mock vectors if offline.
        """
        if self.embeddings:
            try:
                return self.embeddings.embed_query(text)
            except Exception as e:
                logger.error("Failed to call OpenAI Embeddings API, falling back to local hashing.", exc_info=True)
                
        # High-fidelity mock vector generation: deterministic hashing
        return self._generate_mock_vector(text, settings.EMBEDDING_DIMENSION)

    @staticmethod
    def _generate_mock_vector(text: str, dimension: int) -> List[float]:
        """
        Creates a normalized, deterministic 1D list of floats based on the text hash value.
        """
        vector = []
        text_hash = hashlib.sha256(text.encode("utf-8")).digest()
        
        # Expand byte segments to cover the desired dimensions
        for i in range(dimension):
            idx = (i * 3) % len(text_hash)
            val = float(text_hash[idx]) / 255.0
            # Alternate positive/negative values based on indexes
            if i % 2 == 0:
                val = -val
            vector.append(val)
            
        # Normalize the vector to maintain cosine similarity properties
        magnitude = sum(x*x for x in vector) ** 0.5
        if magnitude > 0:
            vector = [x / magnitude for x in vector]
            
        return vector


# Global Embedding Singleton
embedding_service = EmbeddingService()
