"""
CyberSecureGPT RAG Semantic Retriever
Coordinates query embedding, ChromaDB similarity retrieval, and lightweight reranking.
"""

from typing import List, Optional
from app.core.config import settings
from app.core.logger import logger
from app.rag.chroma import chroma_manager
from app.rag.models import RetrievedChunk
from app.rag.reranker import reranker


class RAGRetriever:
    """Semantic vector search retriever with threshold filtering."""

    def __init__(self, top_k: Optional[int] = None):
        self.top_k = top_k or settings.RAG_TOP_K

    def retrieve(self, query: str, top_k: Optional[int] = None) -> List[RetrievedChunk]:
        """Retrieve and rerank relevant chunks for the given query."""
        if not chroma_manager.is_ready:
            logger.warning("[RAG] ChromaManager is not ready for retrieval.")
            return []

        limit = top_k or self.top_k
        # 1. Vector Search via ChromaDB
        raw_chunks = chroma_manager.query(query, top_k=limit * 2)
        if not raw_chunks:
            return []

        # 2. Hybrid Reranking and Filtering
        reranked_chunks = reranker.rerank(query, raw_chunks)
        return reranked_chunks[:limit]


# Global retriever instance
rag_retriever = RAGRetriever()
