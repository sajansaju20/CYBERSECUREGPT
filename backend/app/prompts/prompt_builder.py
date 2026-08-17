import os
from pathlib import Path
from typing import Any, List, Optional

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from app.intent.enums import IntentCategory
from app.prompts.prompt_types import PromptType


class PromptBuilder:

    MAX_PROMPT_LENGTH = 6000
    TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"

    _jinja_env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=False,
        undefined=StrictUndefined,
    )

    @staticmethod
    def _normalize_intent(intent) -> IntentCategory:
        if isinstance(intent, str):
            try:
                return IntentCategory(intent)
            except ValueError:
                return IntentCategory.UNKNOWN
        return intent if isinstance(intent, IntentCategory) else IntentCategory.UNKNOWN

    @staticmethod
    def _resolve_template_name(intent: Optional[IntentCategory], prompt_type: PromptType) -> str:
        mapping = {
            IntentCategory.GREETING: "greeting.txt",
            IntentCategory.SMALL_TALK: "smalltalk.txt",
            IntentCategory.QUICK_QUESTION: "quick.txt",
            IntentCategory.DETAILED_EXPLANATION: "detailed.txt",
            IntentCategory.BLIND_SPOT_ANALYZER: "blindspot.txt",
            IntentCategory.SOC_AUTO_PATCHER: "autopatch.txt",
            IntentCategory.APK_INVESTIGATION: "apk.txt",
            IntentCategory.THREAT_INTELLIGENCE: "threatintel.txt",
            IntentCategory.CTF_MENTOR: "ctf.txt",
            IntentCategory.CAREER_GUIDANCE: "career.txt",
            IntentCategory.REPORT_GENERATION: "detailed.txt",
            IntentCategory.UNKNOWN: "general.txt",
        }

        if intent in mapping:
            return mapping[intent]

        if prompt_type == PromptType.IOC:
            return "general.txt"
        if prompt_type == PromptType.CVE:
            return "general.txt"
        return "general.txt"

    @staticmethod
    def _build_prompt(
        prompt_type: PromptType,
        user_message: str,
        conversation_history: Optional[List[str]] = None,
        additional_context: Optional[str] = None,
        **kwargs,
    ) -> str:

        intent = PromptBuilder._normalize_intent(kwargs.get("intent"))
        template_name = PromptBuilder._resolve_template_name(intent, prompt_type)
        template = PromptBuilder._jinja_env.get_template(template_name)

        memory_context = kwargs.get("memory_context") or {}
        conversation_history = conversation_history or memory_context.get("recent_turns", [])

        context = {
            "user_message": user_message,
            "conversation_history": conversation_history or [],
            "additional_context": additional_context,
            "response_style": kwargs.get("response_style"),
            "intent": intent.value,
            "prompt_type": prompt_type.value,
            "ioc_data": kwargs.get("ioc_data", {}),
            "memory_context": memory_context,
            "recent_turns": memory_context.get("recent_turns", []),
            "summary": memory_context.get("summary", ""),
            "user_goal": memory_context.get("user_goal", ""),
            "important_entities": memory_context.get("important_entities", []),
        }

        prompt = template.render(**context)

        if additional_context:
            prompt += f"\n\n### Context\n{additional_context}"

        if kwargs.get("debug"):
            print(f"[DEBUG] FINAL PROMPT\n{prompt}")

        return prompt

    @staticmethod
    def build(
        prompt_type: PromptType,
        user_message: str,
        conversation_history: Optional[List[str]] = None,
        additional_context: Optional[str] = None,
        **kwargs,
    ) -> str:
        """Build the final prompt, trimming history if necessary."""

        prompt = PromptBuilder._build_prompt(
            prompt_type=prompt_type,
            user_message=user_message,
            conversation_history=conversation_history,
            additional_context=additional_context,
            **kwargs,
        )

        if len(prompt) <= PromptBuilder.MAX_PROMPT_LENGTH:
            return prompt

        trimmed_history = (conversation_history or []).copy()

        while trimmed_history:
            trimmed_history.pop(0)
            prompt = PromptBuilder._build_prompt(
                prompt_type=prompt_type,
                user_message=user_message,
                conversation_history=trimmed_history,
                additional_context=additional_context,
                **kwargs,
            )
            if len(prompt) <= PromptBuilder.MAX_PROMPT_LENGTH:
                return prompt

        return PromptBuilder._build_prompt(
            prompt_type=prompt_type,
            user_message=user_message,
            conversation_history=[],
            additional_context=additional_context,
            **kwargs,
        )