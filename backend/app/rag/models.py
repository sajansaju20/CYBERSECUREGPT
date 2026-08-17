"""
CyberSecureGPT RAG Data Models and Schemas
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    """Normalized text chunk extracted from a source document."""

    chunk_id: str
    document_id: str
    content: str
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Metadata dictionary containing source, filename, page, section, doc_type, content_hash",
    )


class DocumentMetadata(BaseModel):
    """Metadata record for an indexed knowledge-base document."""

    document_id: str
    filename: str
    content_hash: str
    total_chunks: int
    doc_type: str
    file_size_bytes: int
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class RetrievedChunk(BaseModel):
    """Ranked and scored chunk retrieved from ChromaDB."""

    content: str
    score: float = Field(..., description="Normalized similarity score (0.0 to 1.0)")
    distance: float = Field(..., description="ChromaDB raw cosine/L2 distance")
    chunk_id: str
    document_id: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class RAGContext(BaseModel):
    """Synthesized context payload ready for agent prompt injection."""

    formatted_context: str
    chunks: List[RetrievedChunk] = Field(default_factory=list)
    sources: List[str] = Field(default_factory=list)
    citations: List[Dict[str, Any]] = Field(default_factory=list)
    is_empty: bool = True
    retrieval_time_ms: float = 0.0


class IndexResult(BaseModel):
    """Result of an indexing operation."""

    document_id: str
    filename: str
    chunks_indexed: int
    status: str = Field(..., description="indexed | duplicate | failed")
    message: str
