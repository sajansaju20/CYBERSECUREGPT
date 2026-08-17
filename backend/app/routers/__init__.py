"""
CyberSecureGPT API Routers Package
"""

from app.routers.health import router as health_router
from app.routers.chat import router as chat_router
from app.routers.analysis import router as analysis_router
from app.routers.blindspot import router as blindspot_router
from app.routers.autopatch import router as autopatch_router
from app.routers.threat_intel import router as threat_intel_router
from app.routers.apk import router as apk_router
from app.routers.security import router as security_router
from app.routers.rag import router as rag_router

__all__ = [
    "health_router",
    "chat_router",
    "analysis_router",
    "blindspot_router",
    "autopatch_router",
    "threat_intel_router",
    "apk_router",
    "security_router",
    "rag_router",
]