"""
Backward-compatible proxy forwarding to app.nlp.FastIntentClassifier
"""

from app.intent.enums import IntentCategory
from app.nlp.intent_classifier import FastIntentClassifier
from app.nlp.intent_types import IntentType


class IntentResult:
    def __init__(self, intent: IntentCategory, confidence: float, matched_keywords: list, latency_ms: float):
        self.intent = intent
        self.confidence = confidence
        self.matched_keywords = matched_keywords
        self.latency_ms = latency_ms


class IntentClassifier:
    """Delegates to app.nlp.FastIntentClassifier while preserving IntentCategory enum mapping."""

    @staticmethod
    def classify(message: str) -> IntentCategory:
        return IntentClassifier.classify_with_confidence(message).intent

    @staticmethod
    def classify_with_confidence(message: str) -> IntentResult:
        result = FastIntentClassifier.classify_with_confidence(message)

        mapping = {
            IntentType.GREETING: IntentCategory.GREETING,
            IntentType.SMALL_TALK: IntentCategory.SMALL_TALK,
            IntentType.QUICK_QUESTION: IntentCategory.QUICK_QUESTION,
            IntentType.DETAILED_EXPLANATION: IntentCategory.DETAILED_EXPLANATION,
            IntentType.BLINDSPOT: IntentCategory.BLIND_SPOT_ANALYZER,
            IntentType.AUTOPATCH: IntentCategory.SOC_AUTO_PATCHER,
            IntentType.APK_ANALYSIS: IntentCategory.APK_INVESTIGATION,
            IntentType.THREAT_INTELLIGENCE: IntentCategory.THREAT_INTELLIGENCE,
            IntentType.CTF: IntentCategory.CTF_MENTOR,
            IntentType.CAREER: IntentCategory.CAREER_GUIDANCE,
            IntentType.REPORT_GENERATION: IntentCategory.REPORT_GENERATION,
            IntentType.LINUX_COMMAND: IntentCategory.DETAILED_EXPLANATION,
            IntentType.CYBERSECURITY_ANALYSIS: IntentCategory.DETAILED_EXPLANATION,
            IntentType.RAG_QUERY: IntentCategory.DETAILED_EXPLANATION,
            IntentType.UNKNOWN: IntentCategory.UNKNOWN,
        }

        category = mapping.get(result.intent, IntentCategory.UNKNOWN)
        return IntentResult(
            intent=category,
            confidence=result.confidence,
            matched_keywords=result.matched_signals,
            latency_ms=result.processing_time_ms,
        )
