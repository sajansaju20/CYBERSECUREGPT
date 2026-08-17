"""
CyberSecureGPT Lightweight Reranker
Filters and ranks retrieved chunks using similarity thresholds and lexical keyword density without extra LLM calls.
"""

import re
from typing import List, Optional
from app.core.config import settings
from app.rag.models import RetrievedChunk


class LightweightReranker:
    """Fast, local rule-based reranker and relevance filter."""

    def __init__(self, min_relevance: Optional[float] = None):
        self.min_relevance = min_relevance or settings.RAG_MIN_RELEVANCE

    def rerank(self, query: str, chunks: List[RetrievedChunk]) -> List[RetrievedChunk]:
        """Filter below-threshold chunks and adjust ranking based on keyword coverage."""
        if not chunks:
            return []

        # 1. Filter out low similarity results
        filtered = [c for c in chunks if c.score >= self.min_relevance]
        if not filtered:
            return []

        # 2. Extract query keywords
        query_words = set(re.findall(r"\b[a-zA-Z0-9_-]{3,}\b", query.lower()))
        if not query_words:
            return filtered

        # 3. Compute hybrid score (vector score + lexical overlap boost)
        scored_chunks = []
        for chunk in filtered:
            chunk_text = chunk.content.lower()
            overlap_count = sum(1 for w in query_words if w in chunk_text)
            overlap_ratio = overlap_count / len(query_words)

            # Composite score: 70% vector similarity + 30% lexical keyword overlap
            hybrid_score = (chunk.score * 0.70) + (overlap_ratio * 0.30)
            chunk.score = round(hybrid_score, 4)
            scored_chunks.append(chunk)

        # 4. Sort descending by composite score
        scored_chunks.sort(key=lambda x: x.score, reverse=True)
        return scored_chunks


# Global reranker instance
reranker = LightweightReranker()
