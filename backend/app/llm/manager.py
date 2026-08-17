"""
CyberSecureGPT Central LLM Manager
Manages active LLM provider orchestration, routing inference, and health monitoring.
"""

from typing import Any, AsyncGenerator, Dict, Optional
from app.core.config import settings
from app.core.logger import logger
from app.llm.base import BaseLLMProvider
from app.llm.ollama import OllamaProvider


class LLMManager:
    """
    Central manager and single access point for local LLM inference engines.
    """

    def __init__(self):
        provider_name = settings.LLM_PROVIDER.lower()

        if provider_name == "ollama":
            self.provider: BaseLLMProvider = OllamaProvider()
        else:
            raise ValueError(f"Unsupported LLM Provider: {provider_name}. Only 'ollama' is supported.")

        logger.info(
            f"[LLMManager] Active Provider: {self.provider.provider_name()} | Model: {self.provider.model_name()}"
        )

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
    ) -> str:
        """
        Generate a complete assistant response non-streamingly.
        """
        return await self.provider.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
        )

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream generated tokens incrementally.
        """
        async for chunk in self.provider.stream(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
        ):
            yield chunk

    async def health(self) -> Dict[str, Any]:
        """
        Check connectivity and model availability.
        """
        return await self.provider.health()

    def provider_name(self) -> str:
        """Return name of the active provider."""
        return self.provider.provider_name()

    def model_name(self) -> str:
        """Return name of the active model."""
        return self.provider.model_name()


# Singleton Instance
llm_manager = LLMManager()