"""
CyberSecureGPT Local Embedding Provider
Provides local-first vector embeddings using ChromaDB's built-in ONNX all-MiniLM-L6-v2 model.
NO external API keys or paid services required.
"""

from typing import Any, List, Optional
import chromadb.utils.embedding_functions as ef
from app.core.config import settings
from app.core.logger import logger


class LocalEmbeddingProvider:
    """Local ONNX-based embedding function manager."""

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.RAG_EMBEDDING_MODEL
        self._embedding_function = None
        self._is_ready = False
        self._init_embedding_function()

    def _init_embedding_function(self) -> None:
        """Initialize ChromaDB default local ONNX embedding function."""
        try:
            logger.info(f"[RAG] Initializing local embedding function: {self.model_name}")
            # ChromaDB DefaultEmbeddingFunction uses ONNX runtime locally for all-MiniLM-L6-v2
            self._embedding_function = ef.DefaultEmbeddingFunction()
            self._is_ready = True
            logger.info("[RAG] Local ONNX embedding function initialized successfully.")
        except Exception as exc:
            logger.warning(f"[RAG] DefaultEmbeddingFunction initialization fallback: {exc}")
            try:
                self._embedding_function = ef.SentenceTransformerEmbeddingFunction(
                    model_name=self.model_name
                )
                self._is_ready = True
            except Exception as e2:
                logger.error(f"[RAG] Failed to initialize embedding provider: {e2}")
                self._is_ready = False

    @property
    def is_ready(self) -> bool:
        return self._is_ready

    @property
    def embedding_function(self) -> Any:
        return self._embedding_function

    def embed_query(self, text: str) -> List[float]:
        """Generate embedding vector for a single search query."""
        if not self._is_ready or not self._embedding_function:
            raise RuntimeError("Local embedding provider is not initialized.")
        return self._embedding_function([text])[0]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Generate embedding vectors for a batch of text chunks."""
        if not self._is_ready or not self._embedding_function:
            raise RuntimeError("Local embedding provider is not initialized.")
        return self._embedding_function(texts)


# Global local embedding provider singleton
local_embeddings = LocalEmbeddingProvider()
