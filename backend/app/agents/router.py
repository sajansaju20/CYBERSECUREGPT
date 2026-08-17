"""
CyberSecureGPT Deterministic Agent Router
Maps classified IntentTypes and explicit UI modules directly to specialized cybersecurity agents without LLM overhead.
"""

from typing import Dict, Optional, Union
from app.agents.base import BaseAgent
from app.agents.general_agent import GeneralAgent
from app.agents.cybersecurity_agent import CybersecurityAgent
from app.agents.blindspot_agent import BlindSpotAgent
from app.agents.autopatch_agent import AutoPatchAgent
from app.agents.apk_agent import APKAgent
from app.agents.threat_intel_agent import ThreatIntelAgent
from app.agents.ctf_agent import CTFAgent
from app.agents.linux_agent import LinuxAgent
from app.agents.report_agent import ReportAgent
from app.agents.career_agent import CareerAgent
from app.core.logger import logger
from app.llm.manager import LLMManager, llm_manager
from app.nlp.intent_types import IntentType


class AgentRouter:
    """
    Deterministic router directing queries to specialized agents based on FastIntentClassifier output and active UI module.
    """

    def __init__(self, llm: Optional[LLMManager] = None):
        self.llm = llm or llm_manager

        # Initialize all specialized agents
        self.general = GeneralAgent(self.llm)
        self.cybersecurity = CybersecurityAgent(self.llm)
        self.blindspot = BlindSpotAgent(self.llm)
        self.autopatch = AutoPatchAgent(self.llm)
        self.apk = APKAgent(self.llm)
        self.threat_intel = ThreatIntelAgent(self.llm)
        self.ctf = CTFAgent(self.llm)
        self.linux = LinuxAgent(self.llm)
        self.report = ReportAgent(self.llm)
        self.career = CareerAgent(self.llm)

        # Primary IntentType to Agent mapping table
        self._registry: Dict[IntentType, BaseAgent] = {
            IntentType.GREETING: self.general,
            IntentType.SMALL_TALK: self.general,
            IntentType.QUICK_QUESTION: self.general,
            IntentType.DETAILED_EXPLANATION: self.general,
            IntentType.UNKNOWN: self.general,
            IntentType.CYBERSECURITY_ANALYSIS: self.cybersecurity,
            IntentType.BLINDSPOT: self.blindspot,
            IntentType.AUTOPATCH: self.autopatch,
            IntentType.APK_ANALYSIS: self.apk,
            IntentType.THREAT_INTELLIGENCE: self.threat_intel,
            IntentType.CTF: self.ctf,
            IntentType.LINUX_COMMAND: self.linux,
            IntentType.REPORT_GENERATION: self.report,
            IntentType.CAREER: self.career,
            IntentType.RAG_QUERY: self.general,
        }

    def register(self, intent: IntentType, agent: BaseAgent) -> BaseAgent:
        """Register a custom agent override for an intent."""
        self._registry[intent] = agent
        return agent

    def get_agent(
        self,
        intent: Union[IntentType, str, None],
        confidence: Optional[float] = None,
        module: Optional[str] = None,
    ) -> BaseAgent:
        """
        Resolve the specialized agent for the given intent or explicit UI module.
        Falls back to GeneralAgent if confidence is very low (< 0.40) or intent is unknown.
        """
        # Normalize string or legacy enum inputs
        if isinstance(intent, str):
            normalized = None
            for candidate in IntentType:
                if intent.upper() == candidate.value.upper():
                    normalized = candidate
                    break
            intent = normalized or IntentType.UNKNOWN

        # If user explicitly selected a specialized module in UI (unless it's pure greeting/small talk)
        if module and intent not in [IntentType.GREETING, IntentType.SMALL_TALK]:
            mod_lower = module.lower()
            if mod_lower == "ctf":
                logger.debug("[AgentRouter] Module 'ctf' active -> routing to CTFAgent")
                return self.ctf
            elif mod_lower == "blindspot":
                logger.debug("[AgentRouter] Module 'blindspot' active -> routing to BlindSpotAgent")
                return self.blindspot
            elif mod_lower == "autopatch":
                logger.debug("[AgentRouter] Module 'autopatch' active -> routing to AutoPatchAgent")
                return self.autopatch
            elif mod_lower == "apk":
                logger.debug("[AgentRouter] Module 'apk' active -> routing to APKAgent")
                return self.apk
            elif mod_lower == "threatintel":
                logger.debug("[AgentRouter] Module 'threatintel' active -> routing to ThreatIntelAgent")
                return self.threat_intel

        # Low-confidence threshold fallback
        if confidence is not None and confidence < 0.40:
            logger.debug(f"[AgentRouter] Low confidence ({confidence:.2f}) -> falling back to GeneralAgent")
            return self.general

        if intent is None:
            return self.general

        agent = self._registry.get(intent, self.general)
        logger.debug(f"[AgentRouter] Resolved intent '{intent.value if isinstance(intent, IntentType) else intent}' -> {agent.name}")
        return agent