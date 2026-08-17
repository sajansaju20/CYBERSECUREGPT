"""
Common Schemas and API Envelope Models
"""

from typing import Any, Generic, Optional, TypeVar
from datetime import datetime
from pydantic import BaseModel, Field

T = TypeVar("T")


class RequestTimingMetrics(BaseModel):
    """Execution timing measurements in milliseconds."""

    intent_latency_ms: Optional[float] = None
    agent_latency_ms: Optional[float] = None
    time_to_first_token_ms: Optional[float] = None
    generation_latency_ms: Optional[float] = None
    total_latency_ms: Optional[float] = None


class ErrorDetail(BaseModel):
    """Standard error detail representation."""

    code: str = Field(..., description="Error classification code")
    message: str = Field(..., description="Human-readable error description")
    details: Optional[Any] = Field(default=None, description="Optional diagnostic details")


class BaseResponse(BaseModel, Generic[T]):
    """Standard API response envelope."""

    success: bool = True
    message: Optional[str] = None
    data: Optional[T] = None
    error: Optional[ErrorDetail] = None
    timing: Optional[RequestTimingMetrics] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthCheckResponse(BaseModel):
    """System health check response."""

    backend: str = "online"
    version: str = "2.4.0"
    ollama: str = "checking"
    model: str = "qwen2.5:7b"
    rag: str = "ready"
    timestamp: datetime = Field(default_factory=datetime.utcnow)
