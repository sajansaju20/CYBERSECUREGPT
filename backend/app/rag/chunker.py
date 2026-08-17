"""
CyberSecureGPT Document Chunker
Splits loaded documents into semantically coherent overlapping chunks with preserved metadata.
"""

import re
from typing import Any, Dict, List, Optional
from app.core.config import settings
from app.core.logger import logger
from app.rag.loaders import LoadedDocument
from app.rag.models import DocumentChunk


class DocumentChunker:
    """Intelligent semantic chunker using section/paragraph/sentence boundaries."""

    def __init__(
        self,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ):
        self.chunk_size = chunk_size or settings.RAG_CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.RAG_CHUNK_OVERLAP

    def _split_text(self, text: str) -> List[str]:
        """Split text into coherent chunks honoring paragraph and sentence breaks."""
        if len(text) <= self.chunk_size:
            return [text.strip()] if text.strip() else []

        # Split by paragraphs first
        paragraphs = re.split(r"\n\s*\n", text)
        chunks = []
        current_chunk = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            if len(current_chunk) + len(para) + 2 <= self.chunk_size:
                current_chunk = f"{current_chunk}\n\n{para}" if current_chunk else para
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())

                # If the single paragraph exceeds chunk size, split by sentences
                if len(para) > self.chunk_size:
                    sentences = re.split(r"(?<=[.!?])\s+", para)
                    sub_chunk = ""
                    for sent in sentences:
                        if len(sub_chunk) + len(sent) + 1 <= self.chunk_size:
                            sub_chunk = f"{sub_chunk} {sent}" if sub_chunk else sent
                        else:
                            if sub_chunk:
                                chunks.append(sub_chunk.strip())
                            sub_chunk = sent
                    if sub_chunk:
                        current_chunk = sub_chunk
                    else:
                        current_chunk = ""
                else:
                    current_chunk = para

        if current_chunk:
            chunks.append(current_chunk.strip())

        # Apply overlap where possible
        if self.chunk_overlap > 0 and len(chunks) > 1:
            overlapped_chunks = [chunks[0]]
            for i in range(1, len(chunks)):
                prev_overlap = chunks[i - 1][-self.chunk_overlap :]
                overlapped = f"... {prev_overlap}\n{chunks[i]}"
                overlapped_chunks.append(overlapped)
            return overlapped_chunks

        return chunks

    def chunk_document(self, doc: LoadedDocument) -> List[DocumentChunk]:
        """Convert a loaded document into DocumentChunk objects with source metadata."""
        all_chunks: List[DocumentChunk] = []
        chunk_idx = 0

        for page in doc.pages:
            page_chunks = self._split_text(page.text)
            for text_chunk in page_chunks:
                if not text_chunk.strip():
                    continue

                chunk_id = f"{doc.document_id}_p{page.page_number}_c{chunk_idx}"
                metadata = {
                    "document_id": doc.document_id,
                    "filename": doc.filename,
                    "page": page.page_number,
                    "chunk_index": chunk_idx,
                    "doc_type": doc.doc_type,
                    "content_hash": doc.content_hash,
                }

                all_chunks.append(
                    DocumentChunk(
                        chunk_id=chunk_id,
                        document_id=doc.document_id,
                        content=text_chunk,
                        metadata=metadata,
                    )
                )
                chunk_idx += 1

        logger.info(f"[RAG] Chunked '{doc.filename}' into {len(all_chunks)} chunks (size={self.chunk_size})")
        return all_chunks


# Global chunker instance
document_chunker = DocumentChunker()
