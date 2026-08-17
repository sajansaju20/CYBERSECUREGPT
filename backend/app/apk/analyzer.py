"""
CyberSecureGPT APK Static Analysis Engine
Performs safe static inspection of Android package files, manifest auditing, and transparent risk scoring.
"""

import hashlib
import os
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from app.apk.jadx import JADXDecompiler
from app.apk.mobsf import MobSFClient
from app.apk.models import APKAnalysisReport
from app.core.config import settings
from app.core.logger import logger


class APKAnalyzer:
    """Core static APK analysis coordinator."""

    DANGEROUS_PERMISSIONS = {
        "android.permission.READ_SMS": "Can read private SMS messages and 2FA tokens",
        "android.permission.SEND_SMS": "Can send premium SMS messages",
        "android.permission.RECEIVE_SMS": "Can intercept incoming SMS verification codes",
        "android.permission.RECORD_AUDIO": "Can record ambient microphone audio",
        "android.permission.CAMERA": "Can capture photos/video without explicit user prompt",
        "android.permission.ACCESS_FINE_LOCATION": "Can track precise GPS coordinates",
        "android.permission.SYSTEM_ALERT_WINDOW": "Can draw overlays over banking apps to steal credentials",
        "android.permission.READ_CONTACTS": "Can exfiltrate the user's address book",
        "android.permission.WRITE_EXTERNAL_STORAGE": "Can read/modify external storage files",
        "android.permission.REQUEST_INSTALL_PACKAGES": "Can silently download and prompt secondary payload installation",
    }

    SECRET_PATTERNS = [
        ("Google API Key", r"AIza[0-9A-Za-z-_]{35}"),
        ("AWS Access Key", r"AKIA[0-9A-Z]{16}"),
        ("Generic Private Key", r"-----BEGIN (?:RSA )?PRIVATE KEY-----"),
        ("Generic API Secret", r"(?i)(?:api_key|app_secret|client_secret|auth_token)\s*[:=]\s*['\"][0-9a-zA-Z]{16,}['\"]"),
    ]

    def __init__(self):
        self.mobsf = MobSFClient()
        self.jadx = JADXDecompiler()

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Strip path traversal characters and enforce safe alphanumeric names."""
        clean = os.path.basename(filename)
        clean = re.sub(r"[^a-zA-Z0-9._-]", "_", clean)
        return clean or "upload.apk"

    def validate_file(self, file_path: str, filename: str) -> Tuple[bool, Optional[str]]:
        """Validate APK file existence, extension, and size limits."""
        if not os.path.exists(file_path):
            return False, "File does not exist on disk."

        clean_name = self.sanitize_filename(filename)
        if not clean_name.lower().endswith(".apk"):
            return False, "Invalid file format: Only .apk files are supported."

        size_bytes = os.path.getsize(file_path)
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if size_bytes > max_bytes:
            return False, f"File size exceeds maximum upload limit of {settings.MAX_UPLOAD_SIZE_MB}MB."

        return True, None

    def _compute_sha256(self, file_path: str) -> str:
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def _static_zip_inspection(self, file_path: str) -> Dict[str, Any]:
        """Safely inspect APK archive metadata and DEX strings without executing bytecode."""
        findings = {
            "permissions": [],
            "dangerous_permissions": [],
            "activities": [],
            "services": [],
            "receivers": [],
            "hardcoded_secrets": [],
            "network_endpoints": [],
            "cleartext_traffic": False,
        }

        try:
            with zipfile.ZipFile(file_path, "r") as zf:
                file_list = zf.namelist()

                # Read DEX/resource files for string indicators
                for item in file_list:
                    if item.endswith(".dex") or item.endswith(".xml") or item.endswith(".json"):
                        try:
                            content = zf.read(item)
                            text_repr = content.decode("latin-1", errors="ignore")

                            # Check for permissions
                            for perm in self.DANGEROUS_PERMISSIONS.keys():
                                if perm in text_repr and perm not in findings["permissions"]:
                                    findings["permissions"].append(perm)
                                    findings["dangerous_permissions"].append(perm)

                            # Check for secret patterns
                            for label, pat in self.SECRET_PATTERNS:
                                matches = re.findall(pat, text_repr)
                                for m in matches[:2]:
                                    val = m if isinstance(m, str) else m[0]
                                    findings["hardcoded_secrets"].append({"type": label, "match": val[:8] + "..."})

                            # Check for cleartext HTTP endpoints
                            http_urls = re.findall(r"http://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^\s\"'<>]*)?", text_repr)
                            for u in http_urls[:5]:
                                if not u.startswith("http://schemas.android.com"):
                                    findings["network_endpoints"].append(u)
                                    findings["cleartext_traffic"] = True

                        except Exception:
                            continue

        except Exception as exc:
            logger.warning(f"[APK] Static ZIP inspection warning: {exc}")

        return findings

    def _calculate_risk(self, findings: Dict[str, Any]) -> Tuple[int, str, List[str]]:
        """Calculate an explainable risk score based on observed static findings."""
        score = 10
        factors = []

        dangerous_perms = findings.get("dangerous_permissions", [])
        if dangerous_perms:
            perm_weight = min(45, len(dangerous_perms) * 15)
            score += perm_weight
            factors.append(f"{len(dangerous_perms)} dangerous Android permissions detected ({', '.join([p.split('.')[-1] for p in dangerous_perms[:3]])})")

        secrets = findings.get("hardcoded_secrets", [])
        if secrets:
            score += 25
            factors.append(f"{len(secrets)} potential hardcoded API keys/credentials discovered")

        endpoints = findings.get("network_endpoints", [])
        if endpoints:
            score += 15
            factors.append(f"Cleartext HTTP network endpoints observed ({len(endpoints)} detected)")

        score = min(100, score)

        if score >= 80:
            verdict = "CRITICAL"
        elif score >= 60:
            verdict = "HIGH"
        elif score >= 35:
            verdict = "MEDIUM"
        else:
            verdict = "LOW"

        return score, verdict, factors

    async def analyze(self, file_path: str, filename: str) -> APKAnalysisReport:
        """Execute full static analysis pipeline on target APK."""
        safe_name = self.sanitize_filename(filename)
        valid, err = self.validate_file(file_path, safe_name)
        if not valid:
            return APKAnalysisReport(
                file_name=safe_name,
                file_size_bytes=0,
                sha256="",
                status="failed",
                error_message=err,
            )

        logger.info(f"[APK] Starting static analysis on {safe_name}")

        size_bytes = os.path.getsize(file_path)
        sha256_hash = self._compute_sha256(file_path)

        # 1. Base Static Inspection
        zip_findings = self._static_zip_inspection(file_path)

        # 2. Risk Calculation
        score, verdict, factors = self._calculate_risk(zip_findings)

        tools = ["static_heuristic"]

        return APKAnalysisReport(
            file_name=safe_name,
            file_size_bytes=size_bytes,
            sha256=sha256_hash,
            permissions=zip_findings["permissions"],
            dangerous_permissions=zip_findings["dangerous_permissions"],
            hardcoded_secrets=zip_findings["hardcoded_secrets"],
            network_endpoints=list(set(zip_findings["network_endpoints"])),
            cleartext_traffic_permitted=zip_findings["cleartext_traffic"],
            risk_score=score,
            risk_verdict=verdict,
            risk_factors=factors,
            tools_used=tools,
            status="completed",
        )

    async def health(self) -> Dict[str, Any]:
        """Check status of APK analysis engines."""
        mobsf_health = await self.mobsf.health()
        jadx_health = await self.jadx.health()
        return {
            "service": "apk_analysis",
            "status": "online",
            "engines": {
                "heuristic": "online",
                "mobsf": mobsf_health.get("status"),
                "jadx": jadx_health.get("status"),
            },
        }


# Global APK Analyzer instance
apk_analyzer = APKAnalyzer()
