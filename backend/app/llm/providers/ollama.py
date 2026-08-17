"""
Ollama Provider
"""

import asyncio
import time
import ollama

from app.core.config import settings
from app.core.logger import logger
from app.llm.base import BaseLLMProvider


class OllamaProvider(BaseLLMProvider):

    def __init__(self):

        self.client = ollama.AsyncClient(
            host=settings.OLLAMA_HOST
        )

        self.model = settings.OLLAMA_MODEL

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
    ) -> str:

        messages = []

        if system_prompt:
            messages.append(
                {
                    "role": "system",
                    "content": system_prompt,
                }
            )

        messages.append(
            {
                "role": "user",
                "content": prompt,
            }
        )

        options = {
            "temperature": temperature,
            "max_tokens": settings.OLLAMA_MAX_TOKENS,
            "top_p": settings.OLLAMA_TOP_P,
        }

        try:
            logger.info(f"Using model: {self.model}")
            logger.info(f"Ollama Host: {settings.OLLAMA_HOST}")
            logger.info(f"Ollama options: {options}")

            call_start = time.perf_counter()
            response = await self.client.chat(
                model=self.model,
                messages=messages,
                options=options,
            )
            call_elapsed = (time.perf_counter() - call_start) * 1000
            logger.info(f"Ollama generate time: {call_elapsed:.2f} ms")

            return response["message"]["content"]

        except Exception as e:
            logger.exception(e)
            raise

    async def stream(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
    ):

        messages = []

        if system_prompt:
            messages.append(
                {
                    "role": "system",
                    "content": system_prompt,
                }
            )

        messages.append(
            {
                "role": "user",
                "content": prompt,
            }
        )

        options = {
            "temperature": temperature,
            "max_tokens": settings.OLLAMA_MAX_TOKENS,
            "top_p": settings.OLLAMA_TOP_P,
        }

        try:
            stream = await self.client.chat(
                model=self.model,
                messages=messages,
                stream=True,
                options=options,
            )

            async for chunk in stream:
                yield chunk["message"]["content"]
        except asyncio.CancelledError:
            logger.info("Ollama stream cancelled")
            raise
        except Exception as exc:
            logger.exception(exc)
            return

    async def health(self) -> bool:

        try:

            await self.client.ps()

            return True

        except Exception:

            return False

    def provider_name(self) -> str:

        return "ollama"

    def model_name(self) -> str:

        return self.model