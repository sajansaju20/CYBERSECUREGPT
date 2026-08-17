"""
CyberSecureGPT Backend
Main FastAPI Application Entrypoint
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logger import logger
from app.core.middleware import register_middleware
from app.core.exceptions import register_exception_handlers
from app.llm.manager import llm_manager
from app.rag.chroma import chroma_manager
from app.rag.embeddings import local_embeddings
from app.apk.mobsf import mobsf_client
from app.apk.jadx import jadx_runner

from app.routers.health import router as health_router
from app.routers.chat import router as chat_router
from app.routers.analysis import router as analysis_router
from app.routers.blindspot import router as blindspot_router
from app.routers.autopatch import router as autopatch_router
from app.routers.threat_intel import router as threat_intel_router
from app.routers.apk import router as apk_router
from app.routers.security import router as security_router
from app.routers.rag import router as rag_router


# ============================================================
# Application Lifespan & Diagnostics
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 60)
    logger.info(f"Starting {settings.APP_NAME}")
    logger.info(f"Version : {settings.APP_VERSION}")
    logger.info(f"Tagline : {settings.APP_TAGLINE}")
    logger.info("=" * 60)

    # 1. Probe Ollama LLM provider (non-fatal if offline)
    try:
        llm_health = await llm_manager.health()
        ollama_status = "ONLINE" if llm_health.get("status") == "online" else "OFFLINE"
        model_status = settings.OLLAMA_MODEL if llm_health.get("model_available") else f"{settings.OLLAMA_MODEL} (NOT FOUND)"
    except Exception:
        ollama_status = "OFFLINE"
        model_status = f"{settings.OLLAMA_MODEL} (UNREACHABLE)"

    logger.info(f"[STARTUP] Ollama: {ollama_status}")
    logger.info(f"[STARTUP] Model: {model_status}")

    # 2. Check Vector Database & Local Embeddings
    chroma_status = "READY" if chroma_manager.is_ready else "UNAVAILABLE"
    embeddings_status = "READY" if local_embeddings.is_ready else "UNAVAILABLE"
    logger.info(f"[STARTUP] ChromaDB: {chroma_status}")
    logger.info(f"[STARTUP] Embeddings: {embeddings_status}")

    # 3. Check Threat Intelligence Feeds
    nvd_status = "CONFIGURED" if settings.NVD_API_KEY else "AVAILABLE_UNAUTHENTICATED"
    vt_status = "CONFIGURED" if settings.VIRUSTOTAL_API_KEY else "NOT_CONFIGURED"
    abuse_status = "CONFIGURED" if settings.ABUSEIPDB_API_KEY else "NOT_CONFIGURED"
    shodan_status = "CONFIGURED" if settings.SHODAN_API_KEY else "NOT_CONFIGURED"
    logger.info(f"[STARTUP] NVD: {nvd_status}")
    logger.info(f"[STARTUP] VirusTotal: {vt_status}")
    logger.info(f"[STARTUP] AbuseIPDB: {abuse_status}")
    logger.info(f"[STARTUP] Shodan: {shodan_status}")

    # 4. Check Mobile Security Tools
    mobsf_status = "CONFIGURED" if mobsf_client.is_configured else "NOT_CONFIGURED"
    jadx_status = "AVAILABLE" if jadx_runner.is_available() else "NOT_CONFIGURED"
    logger.info(f"[STARTUP] MobSF: {mobsf_status}")
    logger.info(f"[STARTUP] JADX: {jadx_status}")

    logger.info("=" * 60)
    logger.info(f"{settings.APP_NAME} status: ONLINE")
    logger.info("=" * 60)

    yield

    logger.info("=" * 60)
    logger.info(f"Stopping {settings.APP_NAME} Backend")
    logger.info("=" * 60)


# ============================================================
# FastAPI Application Factory
# ============================================================

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="CyberSecureGPT AI Cybersecurity Platform API — Learn. Investigate. Defend.",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ============================================================
# Register Middleware
# ============================================================

register_middleware(app)

# ============================================================
# Register Exception Handlers
# ============================================================

register_exception_handlers(app)

# ============================================================
# Register API Routers
# ============================================================

# Health Probes (/health & /api/health)
app.include_router(health_router)

# Chat Router (/api/chat and legacy /chat)
app.include_router(
    chat_router,
    prefix="/api/chat",
    tags=["Chat"],
)

app.include_router(
    chat_router,
    prefix="/chat",
    tags=["Chat"],
    include_in_schema=False,
)

# Analysis Routers (/analyze and /chat legacy aliases)
app.include_router(
    analysis_router,
    prefix="/analyze",
    tags=["Analysis"],
)

app.include_router(
    analysis_router,
    prefix="/chat",
    tags=["Analysis"],
    include_in_schema=False,
)

# Dedicated Feature Routers
app.include_router(blindspot_router)
app.include_router(autopatch_router)
app.include_router(threat_intel_router)
app.include_router(apk_router)
app.include_router(security_router)
app.include_router(rag_router)


# ============================================================
# Root Endpoint
# ============================================================

@app.get("/", tags=["Root"], summary="Application root status")
async def root():
    return {
        "success": True,
        "message": f"{settings.APP_NAME} Backend Running",
        "data": {
            "application": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "tagline": settings.APP_TAGLINE,
            "status": "running",
        },
    }


# ============================================================
# Startup Log
# ============================================================

logger.info("FastAPI main.py loaded successfully")