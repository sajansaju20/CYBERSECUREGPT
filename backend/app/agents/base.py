"""
CyberSecureGPT Base Agent Architecture
Establishes the unified agent contract, modular prompt assembly, and single-LLM delegation.
"""

from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator, Dict, List, Optional, Union
from app.core.logger import logger
from app.llm.manager import LLMManager, llm_manager
from app.nlp.intent_types import IntentType, ResponseStyle


class BaseAgent(ABC):
    """
    Abstract Base Class for all CyberSecureGPT Specialized Cybersecurity Agents.
    Enforces unified logging, standardized bounded prompt construction, and strict delegation to LLMManager.
    """

    MAX_HISTORY_CHARS = 1200
    MAX_PROMPT_CHARS = 3500

    def __init__(self, llm: Optional[LLMManager] = None):
        self.llm: LLMManager = llm or llm_manager

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for the agent (e.g., 'blindspot', 'autopatch', 'general')."""
        pass

    @property
    @abstractmethod
    def supported_intents(self) -> List[IntentType]:
        """List of IntentTypes this agent specializes in handling."""
        pass

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """Domain-specific cybersecurity system prompt instructions."""
        pass

    def build_prompt(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[Union[ResponseStyle, str]] = None,
        **kwargs,
    ) -> str:
        """
        Assemble user message, conversation memory, RAG context, and response style directives into a bounded prompt.
        """
        history_turns = history or (memory_context or {}).get("recent_turns", [])
        prompt_parts: List[str] = []

        # 1. RAG Context (if present and bounded)
        if memory_context and memory_context.get("rag_context"):
            rag_text = memory_context["rag_context"][:2000]
            prompt_parts.append(
                "### Verified Knowledge Base Context:\n"
                "Use the following retrieved context from uploaded documents as your primary source of truth.\n"
                "If the answer is not supported by the context, state that clearly and do not fabricate facts or page numbers.\n\n"
                f"{rag_text}"
            )

        # 2. Bounded Conversation History (Max 3-4 turns, max 1200 chars total)
        if history_turns:
            compact_history = []
            curr_chars = 0
            for turn in reversed(history_turns[-4:]):
                t_str = turn[:350] + ("..." if len(turn) > 350 else "")
                if curr_chars + len(t_str) > self.MAX_HISTORY_CHARS:
                    break
                compact_history.insert(0, t_str)
                curr_chars += len(t_str)

            if compact_history:
                prompt_parts.append("### Recent Conversation Context:\n" + "\n".join(compact_history))

        # 3. Response Style Directives
        if response_style:
            style_str = response_style.value if hasattr(response_style, "value") else str(response_style)
            prompt_parts.append(f"### Response Style Directive:\n{style_str}")

        # 4. User Input (bounded)
        bounded_message = message[:self.MAX_PROMPT_CHARS]
        prompt_parts.append(f"### User Input:\n{bounded_message}")
        return "\n\n".join(prompt_parts)

    async def handle(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[Union[ResponseStyle, str]] = None,
        **kwargs,
    ) -> str:
        """
        Generate a complete response non-streamingly with bounded token budget.
        """
        prompt = self.build_prompt(
            message=message,
            history=history,
            memory_context=memory_context,
            response_style=response_style,
            **kwargs,
        )
        logger.debug(f"[{self.name}] Generating response for message: {message[:80]}...")
        return await self.llm.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
            max_tokens=kwargs.get("max_tokens", 384),
        )

    async def stream(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[Union[ResponseStyle, str]] = None,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        """
        Stream response token-by-token with bounded token budget.
        """
        prompt = self.build_prompt(
            message=message,
            history=history,
            memory_context=memory_context,
            response_style=response_style,
            **kwargs,
        )
        logger.debug(f"[{self.name}] Initiating stream for message: {message[:80]}...")
        async for chunk in self.llm.stream(
            prompt=prompt,
            system_prompt=self.system_prompt,
            max_tokens=kwargs.get("max_tokens", 384),
        ):
            yield chunk