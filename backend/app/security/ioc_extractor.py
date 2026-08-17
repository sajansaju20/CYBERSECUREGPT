"""
CyberSecureGPT Unified IOC Extractor Bridge
Exposes Step 2 IOC regex pattern extractors for security services and agents.
"""

from typing import List
from app.nlp.ioc_patterns import IOCPatterns
from app.nlp.intent_types import ExtractedIOC


class SecurityIOCExtractor:
    """Convenience bridge for deterministic IOC extraction across security tools."""

    @staticmethod
    def extract(text: str) -> List[ExtractedIOC]:
        """Extract all valid IOCs (IP, domain, hash, CVE, URL) from text."""
        return IOCPatterns.extract_all(text)


security_ioc_extractor = SecurityIOCExtractor()
