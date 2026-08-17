"""
CyberSecureGPT Complete RAG Orchestration Pipeline
Coordinates document loading, deduplication, chunking, ChromaDB indexing, semantic search, and context formatting.
"""

import re
import time
from typing import Any, Dict, List, Optional
from app.core.config import settings
from app.core.logger import logger
from app.nlp.intent_types import IntentType
from app.rag.chroma import chroma_manager
from app.rag.chunker import document_chunker
from app.rag.citations import citation_manager
from app.rag.loaders import DocumentLoader, LoadedDocument
from app.rag.models import DocumentChunk, IndexResult, RAGContext, RetrievedChunk
from app.rag.retriever import rag_retriever


class RAGPipeline:
    """End-to-end RAG workflow engine for CyberSecureGPT."""

    RAG_TRIGGER_PHRASES = {
        "uploaded document", "uploaded pdf", "my document", "my pdf", "uploaded file",
        "in the document", "in the pdf", "from the document", "from the pdf",
        "knowledge base", "based on the document", "based on my file",
        "find in document", "search document", "search pdf", "according to the document",
        "what does the document say", "what does the pdf say",
    }

    def __init__(self):
        self.loader = DocumentLoader
        self.chunker = document_chunker
        self.chroma = chroma_manager
        self.retriever = rag_retriever
        self.max_context_chars = settings.RAG_MAX_CONTEXT_CHARS

    def should_trigger_rag(self, query: str, intent: Optional[IntentType] = None) -> bool:
        """
        Determine if query warrants knowledge base retrieval.
        Greetings and small-talk queries are strictly bypassed.
        """
        if not settings.RAG_ENABLED or not self.chroma.is_ready:
            return False

        if intent in [IntentType.GREETING, IntentType.SMALL_TALK]:
            return False

        if intent == IntentType.RAG_QUERY:
            return True

        lower_query = query.lower()
        for phrase in self.RAG_TRIGGER_PHRASES:
            if phrase in lower_query:
                return True

        # Check for explicit file extension mentions in query
        if re.search(r"\b\w+\.(pdf|txt|md)\b", lower_query):
            return True

        return False

    async def index_document_bytes(self, content: bytes, filename: str) -> IndexResult:
        """Load, chunk, and index a document from raw bytes."""
        t0 = time.perf_counter()

        try:
            # 1. Load and Hash
            loaded_doc = self.loader.load_from_bytes(content, filename)

            # 2. Check for duplicate content
            if self.chroma.is_document_indexed(loaded_doc.content_hash):
                logger.info(f"[RAG] Document '{filename}' already indexed (hash: {loaded_doc.content_hash[:8]}). Skipping duplicate.")
                return IndexResult(
                    document_id=loaded_doc.document_id,
                    filename=filename,
                    chunks_indexed=0,
                    status="duplicate",
                    message=f"Document '{filename}' is already indexed in the knowledge base.",
                )

            # 3. Chunk Document
            chunks = self.chunker.chunk_document(loaded_doc)
            if not chunks:
                return IndexResult(
                    document_id=loaded_doc.document_id,
                    filename=filename,
                    chunks_indexed=0,
                    status="failed",
                    message="No text chunks could be extracted from the document.",
                )

            # 4. Store in ChromaDB
            indexed_count = self.chroma.add_document_chunks(chunks)
            elapsed_ms = (time.perf_counter() - t0) * 1000

            logger.info(f"[RAG] Indexed '{filename}' ({indexed_count} chunks) in {elapsed_ms:.2f} ms")

            return IndexResult(
                document_id=loaded_doc.document_id,
                filename=filename,
                chunks_indexed=indexed_count,
                status="indexed",
                message=f"Successfully indexed '{filename}' ({indexed_count} chunks).",
            )

        except Exception as exc:
            logger.error(f"[RAG] Indexing failed for '{filename}': {exc}")
            return IndexResult(
                document_id="error",
                filename=filename,
                chunks_indexed=0,
                status="failed",
                message=str(exc),
            )

    def retrieve_context(self, query: str, top_k: Optional[int] = None) -> RAGContext:
        """Retrieve relevant chunks and construct a bounded context for the prompt."""
        t0 = time.perf_counter()

        chunks = self.retriever.retrieve(query, top_k=top_k)
        elapsed_ms = (time.perf_counter() - t0) * 1000

        if not chunks:
            return RAGContext(
                formatted_context="",
                chunks=[],
                sources=[],
                citations=[],
                is_empty=True,
                retrieval_time_ms=elapsed_ms,
            )

        # Build bounded formatted context
        context_parts = []
        current_chars = 0
        used_chunks = []

        for idx, chunk in enumerate(chunks, 1):
            filename = chunk.metadata.get("filename", "Unknown Document")
            page = chunk.metadata.get("page", 1)
            header = f"[Source {idx}: {filename} (Page {page}) | Relevance: {chunk.score * 100:.0f}%]"
            chunk_block = f"{header}\n{chunk.content}\n"

            if current_chars + len(chunk_block) > self.max_context_chars:
                # Truncate if partially fits
                remaining_budget = self.max_context_chars - current_chars
                if remaining_budget > 200:
                    truncated_content = chunk.content[: remaining_budget - 50] + "..."
                    context_parts.append(f"{header}\n{truncated_content}\n")
                    used_chunks.append(chunk)
                break

            context_parts.append(chunk_block)
            current_chars += len(chunk_block)
            used_chunks.append(chunk)

        formatted = "\n".join(context_parts)
        citations = citation_manager.extract_citations(used_chunks)
        sources = [c["filename"] for c in citations]

        logger.info(f"[RAG] Retrieved {len(used_chunks)} chunks for query in {elapsed_ms:.2f} ms")

        return RAGContext(
            formatted_context=formatted,
            chunks=used_chunks,
            sources=sources,
            citations=citations,
            is_empty=False,
            retrieval_time_ms=elapsed_ms,
        )

    def list_documents(self) -> List[Any]:
        return self.chroma.list_documents()

    def delete_document(self, document_id: str) -> bool:
        return self.chroma.delete_document(document_id)

    def health(self) -> Dict[str, Any]:
        return self.chroma.health()


# Global RAG pipeline instance
rag_pipeline = RAGPipeline()
