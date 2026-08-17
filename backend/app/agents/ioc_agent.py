"""
CyberSecureGPT IOC Analysis Agent (Legacy Compatible)
"""

from typing import List, Optional
from app.agents.base import BaseAgent
from app.nlp.intent_types import IntentType


class IOCAgent(BaseAgent):
    """
    Legacy IOC Agent compatible with BaseAgent.
    """

    @property
    def name(self) -> str:
        return "ioc"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [IntentType.THREAT_INTELLIGENCE]

    @property
    def system_prompt(self) -> str:
        return "You are CyberSecureGPT's Indicator of Compromise (IOC) Analysis Specialist."