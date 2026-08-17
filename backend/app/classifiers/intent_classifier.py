"""Backward-compatible wrapper for the modular intent analyzer."""

from enum import Enum

from app.intent.classifier import IntentClassifier as ModularIntentClassifier
from app.intent.enums import IntentCategory


class Intent(str, Enum):
    GENERAL = "general"
    CVE = "cve"
    PHISHING = "phishing"
    MALWARE = "malware"
    IOC = "ioc"
    PDF = "pdf"
    CAREER = "career"
    CTF = "ctf"


class IntentClassifier:

    @staticmethod
    def classify(message: str) -> Intent:
        result = ModularIntentClassifier.classify_with_confidence(message)
        mapping = {
            IntentCategory.GREETING: Intent.GENERAL,
            IntentCategory.SMALL_TALK: Intent.GENERAL,
            IntentCategory.QUICK_QUESTION: Intent.GENERAL,
            IntentCategory.DETAILED_EXPLANATION: Intent.GENERAL,
            IntentCategory.BLIND_SPOT_ANALYZER: Intent.GENERAL,
            IntentCategory.SOC_AUTO_PATCHER: Intent.GENERAL,
            IntentCategory.APK_INVESTIGATION: Intent.GENERAL,
            IntentCategory.THREAT_INTELLIGENCE: Intent.GENERAL,
            IntentCategory.CTF_MENTOR: Intent.CTF,
            IntentCategory.CAREER_GUIDANCE: Intent.CAREER,
            IntentCategory.REPORT_GENERATION: Intent.PDF,
            IntentCategory.UNKNOWN: Intent.GENERAL,
        }
        return mapping.get(result.intent, Intent.GENERAL)