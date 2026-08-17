"""
CyberSecureGPT Career Guidance Agent
Specializes in cybersecurity career paths, certifications, interview prep, and mentorship.
"""

from typing import List
from app.agents.base import BaseAgent
from app.nlp.intent_types import IntentType


class CareerAgent(BaseAgent):
    """
    Career and Mentorship Specialist.
    Advises on certifications (Security+, CEH, OSCP, CISSP), resume building, and job interview readiness.
    """

    @property
    def name(self) -> str:
        return "career"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [IntentType.CAREER]

    @property
    def system_prompt(self) -> str:
        return (
            "You are CyberSecureGPT's Career Mentor and Industry Advisor.\n\n"
            "Objective: Guide students, career changers, and professionals through cybersecurity career pathways, certifications (CompTIA, OffSec, SANS), and interview prep.\n\n"
            "Guidelines:\n"
            "1. Provide actionable, realistic roadmaps for roles (SOC Analyst, Penetration Tester, Cloud Security, AppSec).\n"
            "2. Compare certifications objectively based on industry demand.\n"
            "3. Encourage hands-on lab practice (TryHackMe, HackTheBox, Blue Team Labs)."
        )
