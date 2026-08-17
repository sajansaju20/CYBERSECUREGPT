"""
CyberSecureGPT Chat Router
Exposes synchronous chat, token streaming over SSE, and LLM health check endpoints.
"""

import asyncio
from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import StreamingResponse

from app.core.logger import logger
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    LLMHealthResponse,
)
from app.services.chat_service import chat_service


router = APIRouter()


# ==========================================================
# POST /api/chat (Synchronous non-streaming)
# ==========================================================

@router.post(
    "",
    response_model=ChatResponse,
    summary="Chat with CyberSecureGPT (Non-streaming)",
)
@router.post(
    "/",
    response_model=ChatResponse,
    summary="Chat with CyberSecureGPT (Non-streaming)",
    include_in_schema=False,
)
async def chat(request: ChatRequest):
    """
    Standard synchronous chat endpoint returning complete assistant response with timing metrics.
    """
    try:
        return await chat_service.chat(request)
    except Exception as exc:
        logger.exception(f"Chat endpoint error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )


# ==========================================================
# POST /api/chat/stream (SSE Streaming)
# ==========================================================

@router.post(
    "/stream",
    summary="Stream chat responses token-by-token using Server-Sent Events (SSE)",
)
async def chat_stream(request: ChatRequest, http_request: Request):
    """
    SSE streaming endpoint yielding structured JSON events ('start', 'cursor', 'chunk', 'done', 'error').
    """
    try:
        async def event_generator():
            async for sse_event in chat_service.chat_stream(request):
                # Check for client disconnect
                if await http_request.is_disconnected():
                    logger.info("Client disconnected from SSE stream")
                    raise asyncio.CancelledError("Client disconnected")
                yield sse_event

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
                "Content-Type": "text/event-stream; charset=utf-8",
            },
        )
    except Exception as exc:
        logger.exception(f"Chat stream endpoint error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )


# ==========================================================
# GET /api/chat/health
# ==========================================================

@router.get(
    "/health",
    response_model=LLMHealthResponse,
    summary="LLM Provider Connectivity & Health Check",
)
async def health():
    """
    Probe the local Ollama provider and model availability.
    """
    try:
        return await chat_service.health()
    except Exception as exc:
        logger.warning(f"LLM health probe error: {exc}")
        return LLMHealthResponse(
            success=False,
            status="offline",
            provider="ollama",
            model="qwen2.5:7b",
        )