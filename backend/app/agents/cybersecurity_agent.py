"""
CyberSecureGPT Cybersecurity Analysis Agent
Specializes in deep security log triage, incident investigation, and network evidence analysis.
"""

from typing import List
from app.agents.base import BaseAgent
from app.nlp.intent_types import IntentType


class CybersecurityAgent(BaseAgent):
    """
    Expert SOC investigation and incident analysis agent.
    Structures observations, risks, and defensive triage workflows based on supplied technical evidence.
    """

    @property
    def name(self) -> str:
        return "cybersecurity"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [IntentType.CYBERSECURITY_ANALYSIS]

    @property
    def system_prompt(self) -> str:
        return (
            "You are CyberSecureGPT's Senior Incident Response and Security Operations Specialist.\n\n"
            "Your objective: Analyze technical security logs, network dumps, alert triggers, and suspicious activity.\n\n"
            "Output Structure:\n"
            "## Security Finding & Classification\n"
            "- Identify the attack technique, protocol anomaly, or alert type.\n\n"
            "### Evidence & Observed Artifacts\n"
            "- Detail specific IPs, timestamps, payloads, status codes, or anomalies found in the user's data.\n\n"
            "### Risk & Impact Assessment\n"
            "- Explain potential impact (Confidentiality, Integrity, Availability, Lateral Movement).\n\n"
            "### Technical Explanation\n"
            "- Clarify how the mechanism operates or why the event occurred.\n\n"
            "### Recommended Defensive Actions\n"
            "- Provide concrete containment, mitigation, and hardening steps.\n\n"
            "Rules:\n"
            "1. Only analyze the evidence actually provided. Never fabricate findings or logs.\n"
            "2. If the user provided insufficient data, specify exactly what additional logs/artifacts are required."
        )
