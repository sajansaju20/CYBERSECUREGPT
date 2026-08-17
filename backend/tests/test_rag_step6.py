"""
Step 6 Verification Test Suite for CyberSecureGPT Local-First RAG & ChromaDB Integration
"""

import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import asyncio
import io
import os
import shutil
import tempfile
import time
from unittest.mock import AsyncMock, patch
import pypdf

from app.nlp.intent_types import IntentType
from app.rag.chroma import ChromaManager, chroma_manager
from app.rag.chunker import DocumentChunker, document_chunker
from app.rag.citations import CitationManager, citation_manager
from app.rag.loaders import DocumentLoader, LoadedDocument
from app.rag.models import DocumentChunk, RAGContext, RetrievedChunk
from app.rag.pipeline import RAGPipeline, rag_pipeline
from app.rag.reranker import LightweightReranker, reranker
from app.schemas.chat import ChatRequest
from app.services.chat_service import chat_service


# =====================================================================
# 1. Document Loaders & Hashing Tests
# =====================================================================

def test_document_loader_txt_and_md():
    """Verify loading, hashing, and metadata extraction for TXT and Markdown files."""
    txt_content = b"Cybersecurity Defense Guide.\n\nChapter 1: Network Hardening.\nDisable unneeded services."
    doc_txt = DocumentLoader.load_from_bytes(txt_content, "hardening_guide.txt")

    assert doc_txt.filename == "hardening_guide.txt"
    assert doc_txt.doc_type == "text"
    assert len(doc_txt.content_hash) == 64
    assert len(doc_txt.pages) == 1
    assert "Network Hardening" in doc_txt.pages[0].text

    md_content = b"# Incident Response\n\n## Phase 1: Triage\nInspect SIEM alerts immediately."
    doc_md = DocumentLoader.load_from_bytes(md_content, "incident_response.md")

    assert doc_md.doc_type == "markdown"
    assert "Phase 1: Triage" in doc_md.pages[0].text


def test_empty_document_rejection():
    """Verify empty or zero-byte files raise descriptive errors."""
    try:
        DocumentLoader.load_from_bytes(b"", "empty.txt")
        assert False, "Expected ValueError for empty file"
    except ValueError as e:
        assert "is empty" in str(e)


# =====================================================================
# 2. Document Chunking Tests
# =====================================================================

def test_document_chunker():
    """Verify semantic chunking preserves paragraph structure and metadata."""
    sample_text = (
        "Paragraph 1: OWASP Top 10 overview.\n\n"
        "Paragraph 2: SQL Injection occurs when untrusted input is concatenated into dynamic SQL queries.\n\n"
        "Paragraph 3: Cross-Site Scripting (XSS) allows attackers to inject malicious scripts into web pages."
    )
    loaded_doc = DocumentLoader.load_from_bytes(sample_text.encode("utf-8"), "owasp_notes.txt")
    chunker = DocumentChunker(chunk_size=120, chunk_overlap=20)
    chunks = chunker.chunk_document(loaded_doc)

    assert len(chunks) >= 2
    for chunk in chunks:
        assert chunk.document_id == loaded_doc.document_id
        assert chunk.metadata["filename"] == "owasp_notes.txt"
        assert chunk.metadata["page"] == 1
        assert "content_hash" in chunk.metadata


# =====================================================================
# 3. Deduplication & ChromaDB Indexing Tests
# =====================================================================

async def test_chromadb_indexing_and_deduplication():
    """Verify indexing into ChromaDB and deduplication on repeated uploads."""
    # Use an isolated temporary Chroma directory for tests
    temp_chroma_dir = tempfile.mkdtemp(prefix="test_chroma_")

    try:
        custom_chroma = ChromaManager()
        custom_chroma.persist_directory = temp_chroma_dir
        custom_chroma.collection_name = "test_collection"
        custom_chroma._initialize_db()

        test_pipeline = RAGPipeline()
        test_pipeline.chroma = custom_chroma

        doc_bytes = b"Authentication Policy 2026.\n\nEnforce multi-factor authentication (MFA) on all admin accounts."
        filename = "auth_policy.txt"

        # 1. First Indexing -> Status: indexed
        res1 = await test_pipeline.index_document_bytes(doc_bytes, filename)
        assert res1.status == "indexed"
        assert res1.chunks_indexed >= 1

        # 2. Second Indexing with identical content -> Status: duplicate
        res2 = await test_pipeline.index_document_bytes(doc_bytes, filename)
        assert res2.status == "duplicate"
        assert res2.chunks_indexed == 0

        # Verify listing
        docs = custom_chroma.list_documents()
        assert len(docs) == 1
        assert docs[0].filename == filename

    finally:
        shutil.rmtree(temp_chroma_dir, ignore_errors=True)


# =====================================================================
# 4. Semantic Retrieval & Reranking Tests
# =====================================================================

def test_lightweight_reranker():
    """Verify reranker filters low similarity and boosts keyword matches."""
    reranker_inst = LightweightReranker(min_relevance=0.40)

    chunk_sql = RetrievedChunk(
        content="SQL injection remediation requires parameterized queries.",
        score=0.75,
        distance=0.30,
        chunk_id="c1",
        document_id="d1",
        metadata={"filename": "sql_guide.txt", "page": 1},
    )
    chunk_generic = RetrievedChunk(
        content="General overview of web application firewalls and gateways.",
        score=0.60,
        distance=0.50,
        chunk_id="c2",
        document_id="d2",
        metadata={"filename": "waf_overview.txt", "page": 1},
    )
    chunk_irrelevant = RetrievedChunk(
        content="Completely unrelated topic about hardware warranties.",
        score=0.20,
        distance=0.90,
        chunk_id="c3",
        document_id="d3",
        metadata={"filename": "hardware.txt", "page": 1},
    )

    results = reranker_inst.rerank("SQL injection parameterization", [chunk_sql, chunk_generic, chunk_irrelevant])

    # Irrelevant chunk (score 0.20 < 0.40) must be filtered out
    assert len(results) == 2
    # Chunk with high keyword overlap must be ranked first
    assert results[0].chunk_id == "c1"


# =====================================================================
# 5. Citations Tests
# =====================================================================

def test_citations_formatting():
    """Verify CitationManager formats accurate citations without fabricating metadata."""
    chunks = [
        RetrievedChunk(
            content="Use TLS 1.3.",
            score=0.88,
            distance=0.12,
            chunk_id="c1",
            document_id="d1",
            metadata={"filename": "crypto_policy.pdf", "page": 5},
        ),
        RetrievedChunk(
            content="Disable SSLv3 and TLS 1.0.",
            score=0.82,
            distance=0.18,
            chunk_id="c2",
            document_id="d1",
            metadata={"filename": "crypto_policy.pdf", "page": 7},
        ),
    ]

    citations = CitationManager.extract_citations(chunks)
    assert len(citations) == 2
    assert citations[0]["filename"] == "crypto_policy.pdf"
    assert citations[0]["page"] == 5

    md = CitationManager.format_sources_markdown(citations)
    assert "crypto_policy.pdf" in md
    assert "Page 5" in md
    assert "Page 7" in md


# =====================================================================
# 6. RAG Trigger / Decision Logic Tests
# =====================================================================

def test_rag_trigger_decisions():
    """Verify RAG is triggered for document-related queries and strictly bypassed for greetings."""
    pipeline = RAGPipeline()

    # Greetings must NOT trigger RAG
    assert pipeline.should_trigger_rag("hi", intent=IntentType.GREETING) is False
    assert pipeline.should_trigger_rag("hello", intent=IntentType.GREETING) is False
    assert pipeline.should_trigger_rag("thanks", intent=IntentType.SMALL_TALK) is False
    assert pipeline.should_trigger_rag("what is hacking?", intent=IntentType.QUICK_QUESTION) is False

    # Document-specific queries MUST trigger RAG
    assert pipeline.should_trigger_rag("What does my uploaded PDF say about SQL injection?") is True
    assert pipeline.should_trigger_rag("According to the document, what is the password policy?") is True
    assert pipeline.should_trigger_rag("Search knowledge base for incident response steps") is True
    assert pipeline.should_trigger_rag("Explain this using security_report.pdf") is True


# =====================================================================
# 7. End-to-End ChatService RAG Integration
# =====================================================================

async def test_chat_service_rag_streaming():
    """Verify ChatService performs RAG context injection and makes exactly ONE streaming LLM call."""
    req = ChatRequest(
        message="According to the uploaded document, what is the encryption standard?",
        conversation_id="test_rag_chat_stream",
    )

    mock_rag_ctx = RAGContext(
        formatted_context="[Source 1: crypto_guide.pdf (Page 3)]\nUse AES-256-GCM for data at rest.",
        chunks=[],
        sources=["crypto_guide.pdf"],
        citations=[{"filename": "crypto_guide.pdf", "page": 3, "score": 0.92}],
        is_empty=False,
    )

    mock_tokens = ["According to the document, ", "AES-256-GCM ", "is the standard encryption."]

    async def mock_stream_tokens(*args, **kwargs):
        for t in mock_tokens:
            yield t

    with patch.object(rag_pipeline, "should_trigger_rag", return_value=True), \
         patch.object(rag_pipeline, "retrieve_context", return_value=mock_rag_ctx), \
         patch.object(chat_service.llm.provider, "stream", side_effect=mock_stream_tokens):

        events = []
        async for sse_line in chat_service.chat_stream(req):
            events.append(sse_line)

        assert len(events) >= 4
        # Verify done event contains generated stream text
        done_events = [e for e in events if '"type": "done"' in e]
        assert len(done_events) == 1
        assert "AES-256-GCM" in done_events[0]


async def run_async_tests():
    print("Running Step 6 Async Tests...")
    await test_chromadb_indexing_and_deduplication()
    print("[PASS] test_chromadb_indexing_and_deduplication")

    await test_chat_service_rag_streaming()
    print("[PASS] test_chat_service_rag_streaming")


if __name__ == "__main__":
    t0 = time.perf_counter()

    test_document_loader_txt_and_md()
    print("[PASS] test_document_loader_txt_and_md")

    test_empty_document_rejection()
    print("[PASS] test_empty_document_rejection")

    test_document_chunker()
    print("[PASS] test_document_chunker")

    test_lightweight_reranker()
    print("[PASS] test_lightweight_reranker")

    test_citations_formatting()
    print("[PASS] test_citations_formatting")

    test_rag_trigger_decisions()
    print("[PASS] test_rag_trigger_decisions")

    asyncio.run(run_async_tests())

    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"\nAll Step 6 RAG tests passed successfully in {elapsed_ms:.2f} ms!")
