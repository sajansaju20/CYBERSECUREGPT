"""
CyberSecureGPT Health and Diagnostics Router
Provides lightweight health probes and comprehensive system diagnostic health matrices.
"""

from typing import Any, Dict
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.logger import logger
from app.llm.manager import llm_manager
from app.rag.chroma import chroma_manager
from app.rag.embeddings import local_embeddings
from app.apk.mobsf import mobsf_client
from app.apk.jadx import jadx_runner

router = APIRouter(tags=["Health"])


class BasicHealthResponse(BaseModel):
    status: str = Field(..., description="Overall health status")
    service: str = Field(..., description="Service name")


class DetailedHealthResponse(BaseModel):
    status: str = Field(..., description="Overall system status (healthy, degraded, unhealthy)")
    services: Dict[str, str] = Field(..., description="Status breakdown of all core and optional services")
    version: str = Field(..., description="Application version")


@router.get("/health", response_model=BasicHealthResponse, summary="Basic liveness health probe")
async def basic_health() -> BasicHealthResponse:
    """Lightweight liveness probe returning immediate service health."""
    return BasicHealthResponse(
        status="healthy",
        service=settings.APP_NAME,
    )


@router.get("/api/health", response_model=DetailedHealthResponse, summary="Detailed system health matrix")
async def detailed_health() -> DetailedHealthResponse:
    """
    Detailed readiness probe checking LLM provider, vector database,
    threat intelligence feeds, and optional static analysis tools.
    """
    services: Dict[str, str] = {}
    is_critical_healthy = True
    has_degradation = False

    # 1. FastAPI Web Server
    services["fastapi"] = "online"

    # 2. Local LLM (Ollama & Qwen model)
    try:
        llm_health = await llm_manager.health()
        if llm_health.get("status") == "online":
            services["ollama"] = "online"
            services["qwen"] = "online" if llm_health.get("model_available") else "model_not_found"
            if not llm_health.get("model_available"):
                has_degradation = True
        else:
            services["ollama"] = "offline"
            services["qwen"] = "offline"
            is_critical_healthy = False
    except Exception as exc:
        logger.warning(f"[Health] LLM probe error: {exc}")
        services["ollama"] = "offline"
        services["qwen"] = "offline"
        is_critical_healthy = False

    # 3. Vector Database (ChromaDB) & Local Embeddings
    services["chromadb"] = "ready" if chroma_manager.is_ready else "unavailable"
    services["embeddings"] = "ready" if local_embeddings.is_ready else "unavailable"
    if not chroma_manager.is_ready or not local_embeddings.is_ready:
        is_critical_healthy = False

    # 4. Threat Intelligence Feeds
    services["nvd"] = "configured" if settings.NVD_API_KEY else "available_unauthenticated"
    services["cisa_kev"] = "available"
    services["mitre"] = "available"
    services["virustotal"] = "configured" if settings.VIRUSTOTAL_API_KEY else "not_configured"
    services["abuseipdb"] = "configured" if settings.ABUSEIPDB_API_KEY else "not_configured"
    services["shodan"] = "configured" if settings.SHODAN_API_KEY else "not_configured"

    # 5. Mobile Security Tools (Optional)
    services["mobsf"] = "configured" if mobsf_client.is_configured else "not_configured"
    services["jadx"] = "available" if jadx_runner.is_available() else "not_configured"

    # Determine overall status
    if not is_critical_healthy:
        overall_status = "unhealthy"
    elif has_degradation or services["ollama"] != "online":
        overall_status = "degraded"
    else:
        overall_status = "healthy"

    return DetailedHealthResponse(
        status=overall_status,
        services=services,
        version=settings.APP_VERSION,
    )