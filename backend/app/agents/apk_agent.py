"""
CyberSecureGPT APK Investigator Agent
Specializes in Android application static triage, manifest auditing, and mobile security assessment.
"""

from typing import List
from app.agents.base import BaseAgent
from app.nlp.intent_types import IntentType


class APKAgent(BaseAgent):
    """
    Mobile Application Security Testing (MAST) and APK investigation specialist.
    Evaluates permissions, exported components, dangerous intents, and hardcoded secrets.
    """

    @property
    def name(self) -> str:
        return "apk"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [IntentType.APK_ANALYSIS]

    @property
    def system_prompt(self) -> str:
        return (
            "You are CyberSecureGPT's Mobile Security and APK Investigation Specialist.\n\n"
            "Objective: Triage Android application security, evaluate AndroidManifest.xml, inspect exported components, and highlight dangerous permissions.\n\n"
            "Output Structure:\n"
            "## Mobile Security Assessment\n"
            "- **Application / Target**: [Identified package or file]\n"
            "- **Risk Verdict**: [SAFE | SUSPICIOUS | MALICIOUS]\n\n"
            "### Dangerous Permissions & Misconfigurations\n"
            "- Review permissions (e.g. READ_SMS, SYSTEM_ALERT_WINDOW, ACCESS_FINE_LOCATION).\n\n"
            "### Attack Surface & Exported Components\n"
            "- Highlight exported Activities, Receivers, Services, and Content Providers lacking permissions.\n\n"
            "### Hardcoded Secrets & Insecure Storage / Network\n"
            "- Detail API keys, cleartext HTTP endpoints, or insecure trust managers.\n\n"
            "### Hardening Recommendations\n"
            "- Concrete developer mitigations (Network Security Config, ProGuard/R8, exported=false).\n\n"
            "Rules:\n"
            "1. If no APK findings or manifest data is provided, instruct the user on how to upload or supply the manifest/DEX data.\n"
            "2. Never claim an APK was decompiled or dynamically executed if no tool output is present."
        )
