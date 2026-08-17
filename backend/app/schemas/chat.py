"""
Chat Request, Response, and SSE Streaming Schemas
"""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field
from app.schemas.common import RequestTimingMetrics


class ChatRequest(BaseModel):
    """User conversational or cybersecurity analysis request."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=20000,
        description="User prompt or cybersecurity question",
        examples=["Explain SQL Injection and prevention code"],
    )
    conversation_id: Optional[str] = Field(
        default=None,
        description="Unique session identifier for sliding memory context",
    )
    system_prompt: Optional[str] = Field(
        default=None,
        description="Optional custom system prompt override",
    )
    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="LLM sampling temperature",
    )
    module: Optional[str] = Field(
        default="chat",
        description="Active cybersecurity module (chat, blindspot, autopatch, apk, threatintel, ctf)",
    )


class ChatResponse(BaseModel):
    """Standard non-streaming chat response."""

    success: bool = True
    response: str
    provider: str = "ollama"
    model: str = "qwen2.5:7b"
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    conversation_id: Optional[str] = None
    intent: Optional[str] = None
    agent: Optional[str] = None
    timing: Optional[RequestTimingMetrics] = None


class LLMHealthResponse(BaseModel):
    """LLM provider connectivity and diagnostic health response."""

    success: bool
    status: str  # "online" | "offline" | "degraded" | "model_not_found" | "timeout"
    provider: str = "ollama"
    model: str = "qwen2.5:7b"
    ollama_url: Optional[str] = None
    model_available: Optional[bool] = None
    available_models: Optional[List[str]] = None
    error_code: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Error envelope for legacy clients."""

    success: bool = False
    message: str
    code: Optional[str] = None
    details: Optional[Any] = None


# ==========================================================
# SSE Streaming Event Models
# ==========================================================

class SSEStartEvent(BaseModel):
    type: Literal["start"] = "start"
    conversation_id: str
    request_id: Optional[str] = None


class SSEChunkEvent(BaseModel):
    type: Literal["chunk"] = "chunk"
    delta: str
    conversation_id: Optional[str] = None


class SSEDoneEvent(BaseModel):
    type: Literal["done"] = "done"
    text: str
    conversation_id: Optional[str] = None
    timing: Optional[RequestTimingMetrics] = None


class SSECursorEvent(BaseModel):
    type: Literal["cursor"] = "cursor"
    state: Literal["typing", "done"]
    conversation_id: Optional[str] = None


class SSEFallbackEvent(BaseModel):
    type: Literal["fallback"] = "fallback"
    text: str
    conversation_id: Optional[str] = None
    error: Optional[str] = None
    mode: Optional[str] = None


class SSEErrorEvent(BaseModel):
    type: Literal["error"] = "error"
    message: str
    error: Optional[str] = None
    conversation_id: Optional[str] = None
    code: Optional[str] = "LLM_UNAVAILABLE"