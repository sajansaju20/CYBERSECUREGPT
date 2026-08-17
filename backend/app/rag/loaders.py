"""
CyberSecureGPT Document Loaders
Extracts text and metadata from TXT, Markdown, and PDF documents with SHA-256 hashing.
"""

import hashlib
import io
import os
import uuid
from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path
from pydantic import BaseModel
import pypdf

from app.core.logger import logger


class RawDocumentPage(BaseModel):
    page_number: int
    text: str
    section: Optional[str] = None


class LoadedDocument(BaseModel):
    document_id: str
    filename: str
    content_hash: str
    file_size_bytes: int
    doc_type: str
    pages: List[RawDocumentPage]
    total_characters: int


class DocumentLoader:
    """Extracts text content and structured metadata from uploaded files."""

    @staticmethod
    def _compute_hash(content: bytes) -> str:
        return hashlib.sha256(content).hexdigest()

    @classmethod
    def load_from_bytes(cls, content: bytes, filename: str) -> LoadedDocument:
        """Load and extract text from bytes."""
        if not content:
            raise ValueError(f"Document '{filename}' is empty (0 bytes).")

        content_hash = cls._compute_hash(content)
        file_size = len(content)
        ext = Path(filename).suffix.lower()

        pages: List[RawDocumentPage] = []
        doc_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{filename}:{content_hash}"))

        if ext in [".txt", ".md", ".log", ".json", ".py", ".sh", ".sql"]:
            doc_type = "markdown" if ext == ".md" else "text"
            try:
                text = content.decode("utf-8")
            except UnicodeDecodeError:
                text = content.decode("latin-1", errors="ignore")

            if not text.strip():
                raise ValueError(f"Document '{filename}' contains no readable text.")

            pages.append(RawDocumentPage(page_number=1, text=text))

        elif ext == ".pdf":
            doc_type = "pdf"
            try:
                reader = pypdf.PdfReader(io.BytesIO(content))
                if len(reader.pages) == 0:
                    raise ValueError(f"PDF '{filename}' contains 0 pages.")

                for idx, page in enumerate(reader.pages):
                    page_text = page.extract_text() or ""
                    if page_text.strip():
                        pages.append(RawDocumentPage(page_number=idx + 1, text=page_text))

                if not pages:
                    raise ValueError(f"PDF '{filename}' contains no extractable text.")

            except Exception as exc:
                logger.error(f"[RAG] PDF extraction failed for {filename}: {exc}")
                raise ValueError(f"Failed to parse PDF '{filename}': {str(exc)}")
        else:
            raise ValueError(f"Unsupported document format '{ext}'. Supported: .pdf, .txt, .md")

        total_chars = sum(len(p.text) for p in pages)
        logger.info(f"[RAG] Loaded '{filename}' ({doc_type}, {len(pages)} pages, {total_chars} chars)")

        return LoadedDocument(
            document_id=doc_id,
            filename=filename,
            content_hash=content_hash,
            file_size_bytes=file_size,
            doc_type=doc_type,
            pages=pages,
            total_characters=total_chars,
        )

    @classmethod
    def load_from_path(cls, file_path: str) -> LoadedDocument:
        """Load and extract text from a filesystem path."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        filename = os.path.basename(file_path)
        with open(file_path, "rb") as f:
            content = f.read()

        return cls.load_from_bytes(content, filename)
