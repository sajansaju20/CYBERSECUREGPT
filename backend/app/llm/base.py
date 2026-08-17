"""
CyberSecureGPT Base LLM Provider Interface
Defines the standard asynchronous contract for local LLM generation, streaming, and health checks.
"""

from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator, Dict, Optional


class BaseLLMProvider(ABC):
    """
    Abstract Base Class for all LLM Providers (e.g., Local Ollama).
    """

    @abstractmethod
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
        pass

    @abstractmethod
    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream the generated response token-by-token.
        """
        pass

    @abstractmethod
    async def health(self) -> Dict[str, Any]:
        """
        Check connectivity and model availability for the provider.
        Returns structured dictionary: {'provider': str, 'status': 'online'|'offline', 'model': str, 'model_available': bool}
        """
        pass

    @abstractmethod
    def provider_name(self) -> str:
        """Return provider identifier (e.g. 'ollama')."""
        pass

    @abstractmethod
    def model_name(self) -> str:
        """Return primary configured model name."""
        pass