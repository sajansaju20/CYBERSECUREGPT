"""
CyberSecureGPT Ollama Provider
Asynchronous local LLM inference client for Qwen 2.5 7B and Mistral models.
"""

import asyncio
import time
from typing import Any, AsyncGenerator, Dict, List, Optional
import httpx
import ollama

from app.core.config import settings
from app.core.exceptions import (
    LLMUnavailableException,
    ModelNotFoundException,
    OllamaGenerationException,
    OllamaTimeoutException,
    OllamaUnavailableException,
)
from app.core.logger import logger
from app.llm.base import BaseLLMProvider


class OllamaProvider(BaseLLMProvider):
    """
    Production-ready Ollama async provider with timing observability,
    structured error classification, and model availability validation.
    """

    def __init__(
        self,
        host: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[float] = None,
    ):
        self.host = host or settings.OLLAMA_HOST
        self.model = model or settings.OLLAMA_MODEL
        self.fallback_model = settings.OLLAMA_FALLBACK_MODEL
        self.timeout = timeout or settings.OLLAMA_TIMEOUT_SECONDS

        self.client = ollama.AsyncClient(
            host=self.host,
            timeout=self.timeout,
        )

        logger.info(f"[LLM] Ollama initialized | host={self.host} | model={self.model} | timeout={self.timeout}s")

    def _build_messages(self, prompt: str, system_prompt: Optional[str] = None) -> List[Dict[str, str]]:
        """Construct standard chat messages payload."""
        messages: List[Dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        return messages

    def _build_options(
        self,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Construct sampling options for Ollama."""
        return {
            "temperature": temperature if temperature is not None else settings.OLLAMA_TEMPERATURE,
            "num_predict": max_tokens if max_tokens is not None else settings.OLLAMA_MAX_TOKENS,
            "top_p": top_p if top_p is not None else settings.OLLAMA_TOP_P,
        }

    def _classify_and_raise(self, exc: Exception, elapsed_ms: float):
        """Map raw exception into structured domain LLM exception."""
        err_str = str(exc)
        logger.error(f"[LLM] status=error | model={self.model} | elapsed={elapsed_ms:.2f}ms | error={err_str}")

        if isinstance(exc, (httpx.ConnectError, ConnectionRefusedError, ConnectionResetError)) or "connect" in err_str.lower():
            raise OllamaUnavailableException(
                message="Local AI model is currently unavailable.",
                details={"host": self.host, "code": "LLM_UNAVAILABLE", "error": err_str},
            ) from exc
        elif isinstance(exc, (httpx.TimeoutException, asyncio.TimeoutError)) or "timeout" in err_str.lower() or "timed out" in err_str.lower():
            raise OllamaTimeoutException(
                message="The local AI model took too long to respond. Try a shorter challenge input or retry.",
                details={"host": self.host, "code": "LLM_TIMEOUT", "error": err_str},
            ) from exc
        elif "not found" in err_str.lower() or "model" in err_str.lower() and "found" in err_str.lower():
            raise ModelNotFoundException(
                message=f"Model '{self.model}' is not installed in Ollama.",
                details={"model": self.model, "code": "MODEL_NOT_FOUND", "error": err_str},
            ) from exc
        else:
            raise OllamaGenerationException(
                message="Local AI model generation failed during processing.",
                details={"host": self.host, "model": self.model, "code": "LLM_GENERATION_FAILED", "error": err_str},
            ) from exc

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
    ) -> str:
        """
        Execute non-streaming generation with latency tracking.
        """
        messages = self._build_messages(prompt, system_prompt)
        options = self._build_options(temperature, max_tokens, top_p)

        start_time = time.perf_counter()
        logger.info(f"[LLM] provider=ollama | model={self.model} | status=starting")

        try:
            response = await self.client.chat(
                model=self.model,
                messages=messages,
                options=options,
            )
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            logger.info(f"[LLM] status=success | model={self.model} | elapsed={elapsed_ms:.2f}ms ({elapsed_ms/1000:.2f}s)")
            return response["message"]["content"]

        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            self._classify_and_raise(exc, elapsed_ms)

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Execute streaming token generation with TTFT tracking and clean cancellation handling.
        """
        messages = self._build_messages(prompt, system_prompt)
        options = self._build_options(temperature, max_tokens, top_p)

        start_time = time.perf_counter()
        first_token_recorded = False

        logger.info(f"[LLM] provider=ollama | model={self.model} | status=starting")

        try:
            response_stream = await self.client.chat(
                model=self.model,
                messages=messages,
                stream=True,
                options=options,
            )

            async for chunk in response_stream:
                if not first_token_recorded:
                    ttft_ms = (time.perf_counter() - start_time) * 1000
                    logger.info(f"[LLM] first token={ttft_ms:.2f}ms ({ttft_ms/1000:.2f}s)")
                    first_token_recorded = True

                content = chunk.get("message", {}).get("content", "")
                if content:
                    yield content

            total_elapsed_ms = (time.perf_counter() - start_time) * 1000
            logger.info(f"[LLM] generation complete | elapsed={total_elapsed_ms:.2f}ms ({total_elapsed_ms/1000:.2f}s)")

        except asyncio.CancelledError:
            logger.info("[LLM] Stream cancelled by client disconnect")
            raise

        except Exception as exc:
            total_elapsed_ms = (time.perf_counter() - start_time) * 1000
            self._classify_and_raise(exc, total_elapsed_ms)

    async def health(self) -> Dict[str, Any]:
        """
        Probe Ollama server and verify configured model availability.
        Distinguishes: online, model_not_found, offline, timeout.
        """
        try:
            async with httpx.AsyncClient(timeout=4.0) as http_client:
                r = await http_client.get(f"{self.host}/api/tags")
                if r.status_code != 200:
                    return {
                        "success": False,
                        "status": "degraded",
                        "provider": "ollama",
                        "model": self.model,
                        "ollama_url": self.host,
                        "model_available": False,
                        "error_code": "OLLAMA_ERROR",
                    }

                data = r.json()
                available_models = [m.get("name", m.get("model", "")) for m in data.get("models", [])]

                # Exact or prefix match (e.g. qwen2.5:7b or qwen2.5)
                model_base = self.model.split(":")[0]
                is_model_present = any(self.model == m or self.model in m or model_base == m.split(":")[0] for m in available_models)

                status_str = "online" if is_model_present else "model_not_found"
                return {
                    "success": is_model_present,
                    "status": status_str,
                    "provider": "ollama",
                    "model": self.model,
                    "ollama_url": self.host,
                    "model_available": is_model_present,
                    "available_models": available_models,
                    "error_code": None if is_model_present else "MODEL_NOT_FOUND",
                }

        except (httpx.ConnectError, ConnectionRefusedError, ConnectionResetError) as exc:
            logger.warning(f"[LLM] Ollama health check: offline ({exc})")
            return {
                "success": False,
                "status": "offline",
                "provider": "ollama",
                "model": self.model,
                "ollama_url": self.host,
                "model_available": False,
                "error_code": "OLLAMA_OFFLINE",
            }
        except (httpx.TimeoutException, asyncio.TimeoutError) as exc:
            logger.warning(f"[LLM] Ollama health check: timeout ({exc})")
            return {
                "success": False,
                "status": "offline",
                "provider": "ollama",
                "model": self.model,
                "ollama_url": self.host,
                "model_available": False,
                "error_code": "OLLAMA_TIMEOUT",
            }
        except Exception as exc:
            logger.warning(f"[LLM] Ollama health check error: {exc}")
            return {
                "success": False,
                "status": "offline",
                "provider": "ollama",
                "model": self.model,
                "ollama_url": self.host,
                "model_available": False,
                "error_code": "OLLAMA_ERROR",
            }

    def provider_name(self) -> str:
        return "ollama"

    def model_name(self) -> str:
        return self.model
