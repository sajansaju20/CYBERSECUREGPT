"""
CyberSecureGPT Local-First RAG & Knowledge Base Package
"""

from app.rag.models import DocumentChunk, DocumentMetadata, RetrievedChunk, RAGContext, IndexResult
from app.rag.loaders import DocumentLoader, LoadedDocument
from app.rag.chunker import DocumentChunker, document_chunker
from app.rag.embeddings import LocalEmbeddingProvider, local_embeddings
from app.rag.chroma import ChromaManager, chroma_manager
from app.rag.reranker import LightweightReranker, reranker
from app.rag.citations import CitationManager, citation_manager
from app.rag.retriever import RAGRetriever, rag_retriever
from app.rag.pipeline import RAGPipeline, rag_pipeline

__all__ = [
    "DocumentChunk",
    "DocumentMetadata",
    "RetrievedChunk",
    "RAGContext",
    "IndexResult",
    "DocumentLoader",
    "LoadedDocument",
    "DocumentChunker",
    "document_chunker",
    "LocalEmbeddingProvider",
    "local_embeddings",
    "ChromaManager",
    "chroma_manager",
    "LightweightReranker",
    "reranker",
    "CitationManager",
    "citation_manager",
    "RAGRetriever",
    "rag_retriever",
    "RAGPipeline",
    "rag_pipeline",
]
