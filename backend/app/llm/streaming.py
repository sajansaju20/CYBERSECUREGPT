"""
CyberSecureGPT Server-Sent Events (SSE) Stream Formatter
Encodes structured event streams for real-time token streaming, cursor states, and error handling.
"""

import json
from typing import Any, Dict, Optional
from app.schemas.common import RequestTimingMetrics


def format_sse_event(data: Dict[str, Any]) -> str:
    """
    Format a Python dictionary as a strictly-compliant SSE message:
    `data: {"type": "...", ...}\\n\\n`
    Handles unicode, emojis, markdown, and newlines safely via json.dumps.
    """
    json_payload = json.dumps(data, ensure_ascii=False)
    return f"data: {json_payload}\n\n"


def sse_start(conversation_id: str, request_id: Optional[str] = None) -> str:
    """Stream initiation event."""
    return format_sse_event({
        "type": "start",
        "conversation_id": conversation_id,
        "request_id": request_id,
    })


def sse_chunk(delta: str, conversation_id: Optional[str] = None) -> str:
    """Incremental token/chunk event."""
    return format_sse_event({
        "type": "chunk",
        "delta": delta,
        "conversation_id": conversation_id,
    })


def sse_done(
    text: str,
    conversation_id: Optional[str] = None,
    timing: Optional[RequestTimingMetrics] = None,
) -> str:
    """Stream completion event with full accumulated text and optional latency timing."""
    payload: Dict[str, Any] = {
        "type": "done",
        "text": text,
        "conversation_id": conversation_id,
    }
    if timing:
        payload["timing"] = timing.model_dump(exclude_none=True)
    return format_sse_event(payload)


def sse_cursor(state: str, conversation_id: Optional[str] = None) -> str:
    """Cursor state update ('typing' | 'done') for frontend pulse animations."""
    return format_sse_event({
        "type": "cursor",
        "state": state,
        "conversation_id": conversation_id,
    })


def sse_error(
    message: str,
    conversation_id: Optional[str] = None,
    code: str = "STREAM_ERROR",
) -> str:
    """Stream error event with user-safe message and error classification code."""
    return format_sse_event({
        "type": "error",
        "message": message,
        "error": message,  # Dual-compatibility with legacy frontends
        "code": code,
        "conversation_id": conversation_id,
    })


def sse_fallback(
    text: str,
    conversation_id: Optional[str] = None,
    error: Optional[str] = None,
    mode: Optional[str] = None,
) -> str:
    """Non-streaming fallback or stream recovery event."""
    return format_sse_event({
        "type": "fallback",
        "text": text,
        "conversation_id": conversation_id,
        "error": error,
        "mode": mode or "non_streaming",
    })
