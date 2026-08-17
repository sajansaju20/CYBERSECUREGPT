"""
CyberSecureGPT High-Precision IOC Regex Patterns and Extractors
Extracts IPv4, IPv6, Domains, URLs, MD5, SHA-1, SHA-256, CVEs, Emails, and MITRE ATT&CK IDs.
"""

import re
from typing import List
from app.nlp.intent_types import ExtractedIOC


class IOCPatterns:
    """Pre-compiled regular expressions for standard Indicators of Compromise."""

    # IPv4 (Ensures valid 0-255 octets)
    IPV4 = re.compile(
        r"\b(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])"
        r"(?:\.(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])){3}\b"
    )

    # IPv6 (Standard, compressed, link-local, and loopback)
    IPV6 = re.compile(
        r"\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b|"
        r"\b(?:[0-9a-fA-F]{1,4}:){1,7}:|"
        r"\b:(?::[0-9a-fA-F]{1,4}){1,7}\b|"
        r"\b::1\b"
    )

    # URL (HTTP, HTTPS, FTP)
    URL = re.compile(
        r"https?://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?::\d+)?(?:/[^\s]*)?|"
        r"ftp://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?::\d+)?(?:/[^\s]*)?",
        re.IGNORECASE,
    )

    # Domain Name (Restricted to valid domain structures and standard TLDs)
    DOMAIN = re.compile(
        r"\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+"
        r"(?:com|org|net|edu|gov|mil|io|ai|co|uk|de|ca|xyz|info|biz|me|tech|security|app|dev|cloud|live|site|online)\b",
        re.IGNORECASE,
    )

    # Hashes
    MD5 = re.compile(r"\b[a-fA-F0-9]{32}\b")
    SHA1 = re.compile(r"\b[a-fA-F0-9]{40}\b")
    SHA256 = re.compile(r"\b[a-fA-F0-9]{64}\b")

    # CVE Identifier (e.g., CVE-2025-12345)
    CVE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.IGNORECASE)

    # MITRE ATT&CK Technique ID (e.g., T1059, T1059.001)
    MITRE_TECHNIQUE = re.compile(r"\bT\d{4}(?:\.\d{3})?\b", re.IGNORECASE)

    # Email
    EMAIL = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")

    @classmethod
    def extract_all(cls, text: str) -> List[ExtractedIOC]:
        """
        Extract all Indicators of Compromise from text with deduplication and context preservation.
        """
        if not text:
            return []

        results: List[ExtractedIOC] = []
        seen = set()

        # 1. URLs first (to prevent URL parts from matching as bare domains or IPs)
        for match in cls.URL.finditer(text):
            val = match.group(0).rstrip(".,;)")
            if val.lower() not in seen:
                seen.add(val.lower())
                results.append(ExtractedIOC(type="url", value=val))

        # 2. IPv4
        for match in cls.IPV4.finditer(text):
            val = match.group(0)
            # Skip if part of an extracted URL
            if not any(val in item.value for item in results if item.type == "url"):
                if val not in seen:
                    seen.add(val)
                    results.append(ExtractedIOC(type="ipv4", value=val))

        # 3. IPv6
        for match in cls.IPV6.finditer(text):
            val = match.group(0)
            if val not in seen:
                seen.add(val)
                results.append(ExtractedIOC(type="ipv6", value=val))

        # 4. Domains
        for match in cls.DOMAIN.finditer(text):
            val = match.group(0).lower()
            # Avoid domain collision if inside an already extracted URL or email
            if not any(val in item.value.lower() for item in results if item.type == "url"):
                if val not in seen:
                    seen.add(val)
                    results.append(ExtractedIOC(type="domain", value=val))

        # 5. CVEs
        for match in cls.CVE.finditer(text):
            val = match.group(0).upper()
            if val not in seen:
                seen.add(val)
                results.append(ExtractedIOC(type="cve", value=val))

        # 6. MITRE ATT&CK
        for match in cls.MITRE_TECHNIQUE.finditer(text):
            val = match.group(0).upper()
            if val not in seen:
                seen.add(val)
                results.append(ExtractedIOC(type="mitre", value=val))

        # 7. Hashes (order by length descending: SHA-256 -> SHA-1 -> MD5)
        for match in cls.SHA256.finditer(text):
            val = match.group(0).lower()
            if val not in seen:
                seen.add(val)
                results.append(ExtractedIOC(type="sha256", value=val))

        for match in cls.SHA1.finditer(text):
            val = match.group(0).lower()
            if val not in seen:
                seen.add(val)
                results.append(ExtractedIOC(type="sha1", value=val))

        for match in cls.MD5.finditer(text):
            val = match.group(0).lower()
            if val not in seen:
                seen.add(val)
                results.append(ExtractedIOC(type="md5", value=val))

        # 8. Emails
        for match in cls.EMAIL.finditer(text):
            val = match.group(0).lower()
            if val not in seen:
                seen.add(val)
                results.append(ExtractedIOC(type="email", value=val))

        return results
