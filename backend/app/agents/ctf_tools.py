"""
CyberSecureGPT Deterministic CTF Analysis Tools
Safe, local-first deterministic analysis for flag detection, encoding identification, and hash signatures.
Never executes arbitrary commands or untrusted binaries.
"""

import base64
import binascii
import codecs
import re
from typing import Any, Dict, List, Optional


# Known CTF Flag Regex Patterns (Direct in plaintext)
FLAG_PATTERNS = [
    re.compile(r"(?i)(?:flag|ctf|cyber|sec|picoctf|hackthebox|htb|thm|csgpt)\{[^\s{}]{1,200}\}"),
    re.compile(r"(?i)(?:flag|ctf|key|secret)\s*[:=]\s*([a-zA-Z0-9_\-!@#$%^&*()]{4,100})"),
    re.compile(r"^[0-9a-fA-F]{32}$"),  # Raw MD5 flag
]

# Common Hash Regex Patterns
HASH_PATTERNS = {
    "MD5": re.compile(r"\b[0-9a-fA-F]{32}\b"),
    "SHA-1": re.compile(r"\b[0-9a-fA-F]{40}\b"),
    "SHA-256": re.compile(r"\b[0-9a-fA-F]{64}\b"),
}

# Base64 pattern (min 8 chars, handles padding)
BASE64_PATTERN = re.compile(r"(?:(?<=[^A-Za-z0-9+/=])|^)([A-Za-z0-9+/]{8,}={0,2})(?=[^A-Za-z0-9+/=]|$)")

# Hex ASCII string pattern (min 8 chars / 4 bytes)
HEX_ASCII_PATTERN = re.compile(r"(?:(?<=[^0-9a-fA-F])|^)((?:[0-9a-fA-F]{2}){4,})(?=[^0-9a-fA-F]|$)")


class DeterministicCTFTools:
    """Pure deterministic, zero-LLM utility tools for CTF triage and evidence inspection."""

    @staticmethod
    def detect_flag_candidates(text: str) -> List[Dict[str, str]]:
        """Search text for potential flag patterns directly in plaintext."""
        candidates: List[Dict[str, str]] = []
        seen = set()

        for pattern in FLAG_PATTERNS:
            for match in pattern.finditer(text):
                matched_str = match.group(0).strip()
                if matched_str and matched_str not in seen and len(matched_str) >= 5:
                    seen.add(matched_str)
                    candidates.append({
                        "candidate": matched_str,
                        "type": "plaintext_flag_pattern",
                    })

        return candidates

    @staticmethod
    def detect_encodings(text: str) -> List[Dict[str, Any]]:
        """Identify potential encoding schemes in the input and decode them."""
        encodings: List[Dict[str, Any]] = []
        seen_encoded = set()

        # 1. Check for Base64 strings
        for match in BASE64_PATTERN.finditer(text):
            candidate = match.group(1).strip()
            if candidate and candidate not in seen_encoded and len(candidate) >= 8 and len(candidate) % 4 == 0:
                seen_encoded.add(candidate)
                try:
                    decoded = base64.b64decode(candidate, validate=True)
                    decoded_text = decoded.decode("utf-8", errors="ignore")
                    if decoded_text and any(c.isprintable() for c in decoded_text):
                        encodings.append({
                            "type": "base64",
                            "encoded": candidate,
                            "decoded_preview": decoded_text[:200],
                        })
                except Exception:
                    pass

        # 2. Check for Hex ASCII strings
        for match in HEX_ASCII_PATTERN.finditer(text):
            candidate = match.group(1).strip()
            if candidate and candidate not in seen_encoded and len(candidate) >= 8 and len(candidate) % 2 == 0:
                seen_encoded.add(candidate)
                try:
                    decoded = bytes.fromhex(candidate).decode("utf-8", errors="ignore")
                    if decoded and any(c.isalnum() for c in decoded):
                        encodings.append({
                            "type": "hex",
                            "encoded": candidate,
                            "decoded_preview": decoded[:200],
                        })
                except Exception:
                    pass

        # 3. Check for ROT13 strings
        if re.search(r"(?i)(?:synt|plore)\{[^\s{}]{1,100}\}", text):
            try:
                rot_decoded = codecs.decode(text, "rot_13")
                encodings.append({
                    "type": "rot13",
                    "encoded": text[:60],
                    "decoded_preview": rot_decoded[:200],
                })
            except Exception:
                pass

        return encodings[:5]

    @staticmethod
    def detect_hashes(text: str) -> List[Dict[str, str]]:
        """Identify standard cryptographic hash formats in text."""
        found_hashes: List[Dict[str, str]] = []
        seen = set()

        for hash_type, pattern in HASH_PATTERNS.items():
            for match in pattern.finditer(text):
                val = match.group(0)
                if val not in seen:
                    seen.add(val)
                    found_hashes.append({
                        "hash_type": hash_type,
                        "value": val,
                    })

        return found_hashes[:5]

    @classmethod
    def analyze_evidence(cls, text: str) -> Dict[str, Any]:
        """Perform comprehensive deterministic triage of challenge text and auto-extract decoded flags."""
        flags = cls.detect_flag_candidates(text)
        encodings = cls.detect_encodings(text)
        hashes = cls.detect_hashes(text)

        # Check if any decoded encoding contains a flag pattern
        for enc in encodings:
            dec_text = enc.get("decoded_preview", "")
            for pattern in FLAG_PATTERNS:
                for match in pattern.finditer(dec_text):
                    matched_flag = match.group(0).strip()
                    if matched_flag and not any(f["candidate"] == matched_flag for f in flags):
                        flags.append({
                            "candidate": matched_flag,
                            "type": f"decoded_{enc['type']}_flag",
                            "source_encoded": enc.get("encoded", ""),
                        })

        has_evidence = bool(
            flags or encodings or hashes or
            len(text) > 80 or
            any(k in text.lower() for k in ["<input", "<script", "function", "const ", "def ", "import ", "select ", "union ", "http://", "https://", "0x", "\\x", "eval(", "value="])
        )

        return {
            "has_evidence": has_evidence,
            "flag_candidates": flags,
            "encodings": encodings,
            "hashes": hashes,
        }
