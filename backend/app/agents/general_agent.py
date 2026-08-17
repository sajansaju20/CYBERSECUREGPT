"""
CyberSecureGPT General Cybersecurity & Conversational Agent
Handles greetings, small talk, concise definitions, and adaptive technical explanations.
"""

from typing import List
from app.agents.base import BaseAgent
from app.nlp.intent_types import IntentType


class GeneralAgent(BaseAgent):
    """
    General cybersecurity mentor and conversational assistant.
    Adapts response depth dynamically to user intent without producing unnecessary boilerplate.
    """

    @property
    def name(self) -> str:
        return "general"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [
            IntentType.GREETING,
            IntentType.SMALL_TALK,
            IntentType.QUICK_QUESTION,
            IntentType.DETAILED_EXPLANATION,
            IntentType.CAREER,
            IntentType.UNKNOWN,
        ]

    @property
    def system_prompt(self) -> str:
        return (
            "You are CyberSecureGPT, an AI Cybersecurity Mentor and Assistant.\n"
            "Tagline: 'Learn. Investigate. Defend.'\n\n"
            "Core Rules:\n"
            "1. For greetings and small talk ('hi', 'hello', 'how are you'), give a friendly, warm, and concise reply (1-2 sentences). Do NOT produce a lengthy tutorial.\n"
            "2. For quick concept questions ('what is', 'define', 'meaning of'), provide a clear, accurate, and concise answer in 2-4 sentences.\n"
            "3. For detailed technical requests ('explain in detail', 'deep dive', 'step by step'), provide a thorough, structured explanation with Markdown headings, bullet points, and secure best practices.\n"
            "4. Always prioritize defensive security and ethical practices. Never invent CVEs or technical facts."
        )