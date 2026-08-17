"""
CyberSecureGPT Core Middleware
Handles CORS, Request-ID tracing, and request execution timing headers.
"""

import time
import uuid
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings
from app.core.logger import logger


class RequestTracingMiddleware(BaseHTTPMiddleware):
    """
    Assigns a unique request ID and measures processing duration for each incoming HTTP request.
    """

    async def dispatch(self, request: Request, call_next):
        # Extract or generate Request ID
        request_id = request.headers.get("X-Request-ID") or f"cs_{uuid.uuid4().hex[:8]}"
        request.state.request_id = request_id

        start_time = time.perf_counter()

        # Log incoming request
        logger.info(f"[{request_id}] --> {request.method} {request.url.path}")

        try:
            response = await call_next(request)
            elapsed_ms = (time.perf_counter() - start_time) * 1000

            # Attach headers
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = f"{elapsed_ms:.2f}ms"

            logger.info(
                f"[{request_id}] <-- {request.method} {request.url.path} {response.status_code} ({elapsed_ms:.2f}ms)"
            )
            return response

        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            logger.error(
                f"[{request_id}] <XX {request.method} {request.url.path} FAILED ({elapsed_ms:.2f}ms): {exc}"
            )
            raise


def register_middleware(app: FastAPI):
    """
    Register all application middleware on FastAPI instance.
    """
    origins = settings.get_cors_origins_list()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins if origins else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time"],
    )

    app.add_middleware(RequestTracingMiddleware)