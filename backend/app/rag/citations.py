"""
CyberSecureGPT RAG Citations and Source Attributor
Formats structured source citations and document references strictly from verified retrieved chunk metadata.
"""

from typing import Any, Dict, List
from app.rag.models import RetrievedChunk


class CitationManager:
    """Formats verified citations without fabricating source metadata."""

    @staticmethod
    def extract_citations(chunks: List[RetrievedChunk]) -> List[Dict[str, Any]]:
        """Extract unique document sources with page numbers and relevance scores."""
        seen = set()
        citations = []

        for c in chunks:
            filename = c.metadata.get("filename", "Unknown Document")
            page = c.metadata.get("page")
            doc_id = c.document_id

            key = (filename, page)
            if key not in seen:
                seen.add(key)
                citations.append({
                    "document_id": doc_id,
                    "filename": filename,
                    "page": page,
                    "score": c.score,
                    "doc_type": c.metadata.get("doc_type", "document"),
                })

        return citations

    @staticmethod
    def format_sources_markdown(citations: List[Dict[str, Any]]) -> str:
        """Generate a clean Markdown sources list."""
        if not citations:
            return ""

        lines = ["### Referenced Knowledge Base Sources:"]
        for cit in citations:
            filename = cit["filename"]
            page = cit.get("page")
            score = cit.get("score", 0.0)

            if page and page > 0:
                lines.append(f"- **{filename}** — Page {page} (Relevance: {score * 100:.0f}%)")
            else:
                lines.append(f"- **{filename}** (Relevance: {score * 100:.0f}%)")

        return "\n".join(lines)


# Global citation manager instance
citation_manager = CitationManager()
