"""
CyberSecureGPT Fast Deterministic Traditional NLP Intent Classifier
Processes inputs locally in sub-millisecond to low-millisecond timeframes without LLM calls.
"""

import time
from typing import Optional
from app.core.logger import logger
from app.nlp.entity_extractor import EntityExtractor
from app.nlp.intent_types import IntentResult, IntentType, ResponseStyle
from app.nlp.ioc_patterns import IOCPatterns
from app.nlp.rules import IntentRules
from app.nlp.text_processor import TextProcessor


class FastIntentClassifier:
    """
    Ultra-fast traditional NLP intent classifier.
    Combines tokenization, regex IOC extractors, cybersecurity entity extractors,
    and deterministic hierarchical rule scoring.
    """

    @classmethod
    def classify(cls, message: str) -> IntentType:
        """Return the classified IntentType enum directly."""
        return cls.classify_with_confidence(message).intent

    @classmethod
    def classify_with_confidence(cls, message: str) -> IntentResult:
        """
        Execute the deterministic NLP classification pipeline and return complete metadata with measured timing.
        """
        start = time.perf_counter()
        raw_text = (message or "").strip()

        if not raw_text:
            elapsed_ms = (time.perf_counter() - start) * 1000
            return IntentResult(
                intent=IntentType.UNKNOWN,
                confidence=0.0,
                response_style=ResponseStyle.ADAPTIVE.value,
                entities=[],
                iocs=[],
                matched_signals=["empty_input"],
                processing_time_ms=round(elapsed_ms, 3),
                raw_input="",
                normalized_input="",
            )

        # 1. Text Normalization
        clean_text, _ = TextProcessor.extract_code_blocks(raw_text)
        normalized_text = TextProcessor.normalize_for_classification(clean_text)
        tokens = TextProcessor.tokenize(normalized_text)

        # 2. IOC Extraction (from raw input to preserve casing and symbols)
        iocs = IOCPatterns.extract_all(raw_text)

        # 3. Cybersecurity Entity Extraction
        entities = EntityExtractor.extract(raw_text)

        # 4. Rule Evaluation & Priority Scoring
        intent, confidence, response_style, signals = IntentRules.evaluate(
            raw_text=raw_text,
            normalized_text=normalized_text,
            tokens=tokens,
            iocs=iocs,
            entities=entities,
        )

        elapsed_ms = (time.perf_counter() - start) * 1000

        # Structured debug log
        logger.debug(
            f"[INTENT] detected={intent.value} | conf={confidence:.2f} | style={response_style.value} | iocs={len(iocs)} | entities={len(entities)} | latency={elapsed_ms:.3f}ms"
        )

        return IntentResult(
            intent=intent,
            confidence=round(confidence, 2),
            response_style=response_style.value,
            entities=entities,
            iocs=iocs,
            matched_signals=signals,
            processing_time_ms=round(elapsed_ms, 3),
            raw_input=raw_text,
            normalized_input=normalized_text,
        )


# Backward-compatible alias
IntentClassifier = FastIntentClassifier
