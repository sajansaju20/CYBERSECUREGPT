"""
CyberSecureGPT LLM Package
Provides local Ollama inference, token streaming, and SSE event serialization.
"""

from app.llm.base import BaseLLMProvider
from app.llm.ollama import OllamaProvider
from app.llm.manager import LLMManager, llm_manager
from app.llm.streaming import (
    format_sse_event,
    sse_start,
    sse_chunk,
    sse_done,
    sse_cursor,
    sse_error,
    sse_fallback,
)
from app.llm.prompts import CYBERSECUREGPT_SYSTEM_PROMPT, format_user_prompt

__all__ = [
    "BaseLLMProvider",
    "OllamaProvider",
    "LLMManager",
    "llm_manager",
    "format_sse_event",
    "sse_start",
    "sse_chunk",
    "sse_done",
    "sse_cursor",
    "sse_error",
    "sse_fallback",
    "CYBERSECUREGPT_SYSTEM_PROMPT",
    "format_user_prompt",
]