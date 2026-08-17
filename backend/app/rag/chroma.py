"""
CyberSecureGPT ChromaDB Vector Store Manager
Persistent local vector database integration for semantic knowledge retrieval and document indexing.
"""

import os
from typing import Any, Dict, List, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.config import settings
from app.core.logger import logger
from app.rag.embeddings import local_embeddings
from app.rag.models import DocumentChunk, DocumentMetadata, RetrievedChunk


class ChromaManager:
    """Singleton ChromaDB persistence manager."""

    def __init__(self):
        self.persist_directory = settings.CHROMA_PERSIST_DIRECTORY
        self.collection_name = settings.CHROMA_COLLECTION_NAME
        self._client: Optional[chromadb.ClientAPI] = None
        self._collection = None
        self._is_initialized = False

        self._initialize_db()

    def _initialize_db(self) -> None:
        """Initialize persistent ChromaDB client and collection."""
        try:
            os.makedirs(self.persist_directory, exist_ok=True)
            logger.info(f"[ChromaDB] Initializing persistent store at: {self.persist_directory}")

            self._client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=ChromaSettings(anonymized_telemetry=False),
            )

            # Get or create persistent collection
            self._collection = self._client.get_or_create_collection(
                name=self.collection_name,
                embedding_function=local_embeddings.embedding_function,
                metadata={"description": "CyberSecureGPT Knowledge Base"},
            )

            self._is_initialized = True
            logger.info(f"[ChromaDB] Collection '{self.collection_name}' ready. (Existing chunks: {self._collection.count()})")

        except Exception as exc:
            logger.error(f"[ChromaDB] Initialization error: {exc}")
            self._is_initialized = False

    @property
    def is_ready(self) -> bool:
        return self._is_initialized and self._collection is not None

    def is_document_indexed(self, content_hash: str) -> bool:
        """Check if a document with the identical content hash is already present."""
        if not self.is_ready:
            return False
        try:
            results = self._collection.get(
                where={"content_hash": content_hash},
                limit=1,
            )
            return bool(results and results.get("ids"))
        except Exception:
            return False

    def add_document_chunks(self, chunks: List[DocumentChunk]) -> int:
        """Add or upsert a list of document chunks into ChromaDB."""
        if not self.is_ready or not chunks:
            return 0

        ids = [c.chunk_id for c in chunks]
        documents = [c.content for c in chunks]
        metadatas = [c.metadata for c in chunks]

        # Use upsert to prevent duplicate chunk ID collisions
        self._collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )

        logger.info(f"[ChromaDB] Indexed {len(chunks)} chunks for doc '{chunks[0].metadata.get('filename')}'")
        return len(chunks)

    def query(self, query_text: str, top_k: Optional[int] = None) -> List[RetrievedChunk]:
        """Query ChromaDB for top-K semantically similar chunks."""
        if not self.is_ready or not query_text.strip():
            return []

        k = top_k or settings.RAG_TOP_K
        total_items = self._collection.count()
        if total_items == 0:
            return []

        query_k = min(k, total_items)

        try:
            results = self._collection.query(
                query_texts=[query_text],
                n_results=query_k,
                include=["documents", "metadatas", "distances"],
            )

            retrieved: List[RetrievedChunk] = []

            if not results or not results["ids"] or not results["ids"][0]:
                return []

            ids = results["ids"][0]
            docs = results["documents"][0]
            metadatas = results["metadatas"][0]
            distances = results["distances"][0] if results.get("distances") else [0.0] * len(ids)

            for chunk_id, content, meta, dist in zip(ids, docs, metadatas, distances):
                # Normalize distance to 0.0 - 1.0 similarity score
                # For cosine distance, similarity = 1.0 - (distance / 2.0)
                # For L2/other, similarity = 1.0 / (1.0 + distance)
                similarity = max(0.0, min(1.0, 1.0 / (1.0 + float(dist))))

                doc_id = meta.get("document_id", "unknown")

                retrieved.append(
                    RetrievedChunk(
                        content=content,
                        score=round(similarity, 4),
                        distance=round(float(dist), 4),
                        chunk_id=chunk_id,
                        document_id=doc_id,
                        metadata=meta,
                    )
                )

            return retrieved

        except Exception as exc:
            logger.error(f"[ChromaDB] Query error: {exc}")
            return []

    def list_documents(self) -> List[DocumentMetadata]:
        """List unique indexed documents and chunk statistics."""
        if not self.is_ready:
            return []

        try:
            all_meta = self._collection.get(include=["metadatas"])
            metadatas = all_meta.get("metadatas", [])

            docs_map: Dict[str, Dict[str, Any]] = {}

            for m in metadatas:
                doc_id = m.get("document_id")
                if not doc_id:
                    continue

                if doc_id not in docs_map:
                    docs_map[doc_id] = {
                        "document_id": doc_id,
                        "filename": m.get("filename", "unknown"),
                        "content_hash": m.get("content_hash", ""),
                        "doc_type": m.get("doc_type", "text"),
                        "total_chunks": 0,
                        "file_size_bytes": 0,
                    }
                docs_map[doc_id]["total_chunks"] += 1

            return [DocumentMetadata(**v) for v in docs_map.values()]

        except Exception as exc:
            logger.error(f"[ChromaDB] list_documents error: {exc}")
            return []

    def delete_document(self, document_id: str) -> bool:
        """Delete all chunks associated with a specific document_id."""
        if not self.is_ready:
            return False

        try:
            self._collection.delete(where={"document_id": document_id})
            logger.info(f"[ChromaDB] Deleted document {document_id}")
            return True
        except Exception as exc:
            logger.error(f"[ChromaDB] Failed to delete document {document_id}: {exc}")
            return False

    def count(self) -> int:
        """Get total number of chunks indexed."""
        return self._collection.count() if self.is_ready else 0

    def health(self) -> Dict[str, Any]:
        """Check vector store status and statistics."""
        return {
            "status": "ready" if self.is_ready else "unavailable",
            "vector_store": "chroma",
            "persist_directory": self.persist_directory,
            "collection": self.collection_name,
            "embedding_model": settings.RAG_EMBEDDING_MODEL,
            "chunk_count": self.count(),
            "document_count": len(self.list_documents()),
        }


# Global ChromaDB manager singleton
chroma_manager = ChromaManager()
