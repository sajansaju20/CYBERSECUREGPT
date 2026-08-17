"""
CyberSecureGPT Text Processor
Handles fast text normalization, tokenization, and safe cyber-syntax sanitization.
"""

import re
from typing import List, Tuple


class TextProcessor:
    """Fast, deterministic string normalizer and tokenizer for cybersecurity payloads."""

    # Patterns for preserving code blocks
    CODE_BLOCK_PATTERN = re.compile(r"```[\s\S]*?```|`[^`]+`")

    # Cyber token delimiter pattern (keeps dots, colons, hyphens, slashes for IOCs)
    CYBER_TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9_\-\.\:\/]+|[^\s\w]")

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Collapse redundant whitespace while preserving essential formatting."""
        if not text:
            return ""
        return re.sub(r"[ \t]+", " ", text).strip()

    @staticmethod
    def normalize_for_classification(text: str) -> str:
        """
        Produce a lowercase, clean string ideal for keyword and rule evaluation,
        without altering original IOC strings.
        """
        if not text:
            return ""
        # Remove trailing and repeated punctuation except within words
        cleaned = re.sub(r"[?!.,;]+$", "", text.strip().lower())
        # Collapse multiple spaces
        cleaned = re.sub(r"\s+", " ", cleaned)
        return cleaned.strip()

    @staticmethod
    def tokenize(text: str) -> List[str]:
        """
        Fast tokenization that extracts alphanumeric words and cyber-specific tokens.
        """
        if not text:
            return []
        normalized = text.lower()
        # Find alphanumeric tokens plus cyber characters
        tokens = re.findall(r"[a-z0-9_\-\.]+", normalized)
        return [t.strip(".-_") for t in tokens if t.strip(".-_")]

    @staticmethod
    def extract_code_blocks(text: str) -> Tuple[str, List[str]]:
        """
        Separate raw code blocks from explanatory text to prevent code syntax
        from skewing natural language intent classification.
        """
        if not text:
            return "", []

        code_blocks = TextProcessor.CODE_BLOCK_PATTERN.findall(text)
        text_without_code = TextProcessor.CODE_BLOCK_PATTERN.sub(" [CODE_SNIPPET] ", text)
        clean_text = TextProcessor.normalize_whitespace(text_without_code)

        return clean_text, code_blocks
