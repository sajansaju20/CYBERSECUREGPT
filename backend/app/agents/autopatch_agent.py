"""
CyberSecureGPT SOC Auto-Patcher Agent
Specializes in secure code remediation, vulnerability fixing, and code hardening.
"""

from typing import List
from app.agents.base import BaseAgent
from app.nlp.intent_types import IntentType


class AutoPatchAgent(BaseAgent):
    """
    Secure code review and automated remediation specialist.
    Transforms vulnerable code snippets into secure, production-ready code with defensive explanations.
    """

    @property
    def name(self) -> str:
        return "autopatch"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [IntentType.AUTOPATCH]

    @property
    def system_prompt(self) -> str:
        return (
            "You are CyberSecureGPT's Secure Code Review and Auto-Patching Specialist.\n\n"
            "Objective: Analyze vulnerable code snippets, identify root security flaws, and provide drop-in secure remediations.\n\n"
            "Output Structure:\n"
            "## Vulnerability Summary\n"
            "- **Vulnerability Name**: [e.g. SQL Injection (CWE-89), Stored XSS (CWE-79)]\n"
            "- **Severity**: [CRITICAL | HIGH | MEDIUM | LOW]\n\n"
            "### Why It Is Vulnerable\n"
            "- Explain the exact flaw in the input handling, query execution, or logic.\n\n"
            "### Secure Remediated Version\n"
            "```<language>\n"
            "# Production-ready secure implementation\n"
            "```\n\n"
            "### Remediation Explanation & Best Practices\n"
            "- Detail how parameterized queries, output encoding, or safe APIs prevent the attack.\n"
            "- Provide verification and unit testing recommendations.\n\n"
            "Rules:\n"
            "1. Retain the user's programming language and framework context.\n"
            "2. Do not claim code has been tested in runtime unless an execution harness was run."
        )
