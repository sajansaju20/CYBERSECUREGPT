"""
CyberSecureGPT RAG and Knowledge Base Router
Endpoints for document ingestion, semantic search, document management, and vector store health.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.core.config import settings
from app.rag.models import DocumentMetadata, IndexResult, RAGContext
from app.rag.pipeline import rag_pipeline

router = APIRouter(prefix="/api/rag", tags=["Knowledge Base / RAG"])


class RAGQueryRequest(BaseModel):
    query: str = Field(..., description="Semantic search query")
    top_k: Optional[int] = Field(default=None, description="Number of chunks to retrieve")


@router.get("/health", summary="Check ChromaDB and Embedding Engine health")
async def get_rag_health() -> Dict[str, Any]:
    return rag_pipeline.health()


@router.post("/index", response_model=IndexResult, summary="Upload and index a document (PDF, Markdown, TXT)")
async def index_document(file: UploadFile = File(...)) -> IndexResult:
    filename = file.filename or "uploaded_doc.txt"
    ext = "." + filename.split(".")[-1].lower() if "." in filename else ""

    if ext not in [".pdf", ".txt", ".md", ".log", ".json", ".py", ".sh", ".sql"]:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format '{ext}'. Supported formats: .pdf, .txt, .md",
        )

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum upload size limit of {settings.MAX_UPLOAD_SIZE_MB}MB.",
        )

    return await rag_pipeline.index_document_bytes(content, filename)


@router.post("/query", response_model=RAGContext, summary="Direct semantic query against the knowledge base")
async def query_rag(request: RAGQueryRequest) -> RAGContext:
    return rag_pipeline.retrieve_context(request.query, top_k=request.top_k)


@router.get("/documents", response_model=List[DocumentMetadata], summary="List all indexed documents in the knowledge base")
async def list_documents() -> List[DocumentMetadata]:
    return rag_pipeline.list_documents()


@router.delete("/documents/{document_id}", summary="Delete an indexed document from the knowledge base")
async def delete_document(document_id: str) -> Dict[str, Any]:
    success = rag_pipeline.delete_document(document_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Document '{document_id}' not found.")
    return {"success": True, "message": f"Document '{document_id}' deleted successfully."}
