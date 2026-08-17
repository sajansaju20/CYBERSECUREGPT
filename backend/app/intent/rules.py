import re
from typing import Dict, List, Tuple

try:
    import spacy
except ImportError:  # pragma: no cover - optional dependency
    spacy = None

try:
    from nltk.tokenize import word_tokenize
except ImportError:  # pragma: no cover - optional dependency
    word_tokenize = None

from app.intent.enums import IntentCategory
from app.intent.keywords import IntentKeywords


SPACY_NLP = spacy.blank("en") if spacy is not None else None


class IntentRules:
    """Rule-based matching with lightweight NLP preprocessing."""

    @staticmethod
    def normalize(text: str) -> str:
        return re.sub(r"\s+", " ", text.lower()).strip()

    @staticmethod
    def tokenize(text: str) -> List[str]:
        if SPACY_NLP is not None:
            tokens = [token.lemma_.lower() for token in SPACY_NLP(text) if not token.is_space]
            return [token for token in tokens if token]

        if word_tokenize is not None:
            return [token.lower() for token in word_tokenize(text) if token.isalnum()]

        return [token for token in re.findall(r"[a-z0-9']+", text.lower()) if token]

    @staticmethod
    def contains_keyword(text: str, keywords: set) -> bool:
        normalized = IntentRules.normalize(text)
        for keyword in keywords:
            if re.search(r"\b" + re.escape(keyword) + r"\b", normalized):
                return True
        return False

    @staticmethod
    def match(text: str) -> Tuple[IntentCategory, float, List[str]]:
        normalized = IntentRules.normalize(text)
        tokens = IntentRules.tokenize(normalized)
        matched: List[str] = []

        if not normalized:
            return IntentCategory.UNKNOWN, 0.0, []

        if IntentRules.contains_keyword(normalized, IntentKeywords.GREETING):
            matched.append("greeting")
            return IntentCategory.GREETING, 0.96, matched

        if IntentRules.contains_keyword(normalized, IntentKeywords.SMALL_TALK):
            matched.append("small_talk")
            return IntentCategory.SMALL_TALK, 0.92, matched

        if len(tokens) <= 4 and any(token in {"hi", "hello", "hey", "thanks", "thank", "bye"} for token in tokens):
            matched.append("greeting")
            return IntentCategory.GREETING, 0.94, matched

        if len(tokens) <= 6 and any(token in {"how", "what", "who", "why", "when", "where"} for token in tokens):
            if any(token in {"you", "are", "doing", "day", "going", "up"} for token in tokens):
                matched.append("small_talk")
                return IntentCategory.SMALL_TALK, 0.9, matched

        if IntentRules.contains_keyword(normalized, IntentKeywords.QUICK_QUESTION):
            matched.append("quick_question")
            return IntentCategory.QUICK_QUESTION, 0.82, matched

        if IntentRules.contains_keyword(normalized, IntentKeywords.DETAILED_EXPLANATION):
            matched.append("detailed_explanation")
            return IntentCategory.DETAILED_EXPLANATION, 0.84, matched

        score_map: Dict[IntentCategory, float] = {}
        for category, keywords in IntentKeywords.get_all().items():
            if category in {"greeting", "small_talk", "quick_question", "detailed_explanation"}:
                continue
            if IntentRules.contains_keyword(normalized, keywords):
                score_map[IntentCategory[category.upper()]] = 0.85

        if not score_map:
            if tokens and len(tokens) <= 3:
                return IntentCategory.UNKNOWN, 0.45, []
            return IntentCategory.UNKNOWN, 0.3, []

        best_category = max(score_map.items(), key=lambda item: item[1])[0]
        return best_category, score_map[best_category], [best_category.value]
