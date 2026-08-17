"""
CyberSecureGPT Defensive Security Log Analyzer
Performs deterministic parsing of authentication logs, web access logs, and attack patterns without LLM overhead.
"""

import re
from typing import Any, Dict, List
from pydantic import BaseModel


class LogAnalysisSummary(BaseModel):
    total_lines: int
    suspicious_events_count: int
    attack_types_detected: List[str]
    source_ips: List[str]
    failed_logins: List[Dict[str, str]]
    status_code_distribution: Dict[str, int]
    summary_verdict: str


class LogAnalyzer:
    """Deterministic log triage engine for auth.log, syslog, and Nginx/Apache access logs."""

    # Attack Signature Regexes
    SQLI_PATTERNS = [
        r"(?i)union\s+select",
        r"(?i)'\s*or\s*'1'\s*=\s*'1'",
        r"(?i)--\s*$",
        r"(?i)/\*.*\*/",
        r"(?i)information_schema",
    ]
    XSS_PATTERNS = [
        r"(?i)<script\b",
        r"(?i)javascript:",
        r"(?i)onerror\s*=",
        r"(?i)onload\s*=",
    ]
    TRAVERSAL_PATTERNS = [
        r"\.\./\.\.",
        r"/etc/passwd",
        r"win\.ini",
    ]
    SSH_FAILED_PATTERN = r"(?i)failed password for (?:invalid user )?(\w+) from (\d+\.\d+\.\d+\.\d+)"

    @classmethod
    def parse_logs(cls, raw_logs: str) -> LogAnalysisSummary:
        """Parse raw log snippet into structured telemetry findings."""
        lines = [line.strip() for line in raw_logs.strip().split("\n") if line.strip()]
        total_lines = len(lines)

        suspicious_count = 0
        attack_types = set()
        source_ips = set()
        failed_logins = []
        status_codes: Dict[str, int] = {}

        # Extract IPv4s
        ip_pattern = r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"

        for line in lines:
            # 1. IP extraction
            for ip in re.findall(ip_pattern, line):
                source_ips.add(ip)

            # 2. HTTP Status Code extraction
            http_status_match = re.search(r'"\s+(\d{3})\s+', line)
            if http_status_match:
                code = http_status_match.group(1)
                status_codes[code] = status_codes.get(code, 0) + 1

            # 3. SSH Failed Passwords
            ssh_match = re.search(cls.SSH_FAILED_PATTERN, line)
            if ssh_match:
                user, ip = ssh_match.groups()
                failed_logins.append({"user": user, "ip": ip})
                attack_types.add("SSH Brute Force")
                suspicious_count += 1

            # 4. Web Attack Signatures
            for pat in cls.SQLI_PATTERNS:
                if re.search(pat, line):
                    attack_types.add("SQL Injection (SQLi)")
                    suspicious_count += 1
                    break

            for pat in cls.XSS_PATTERNS:
                if re.search(pat, line):
                    attack_types.add("Cross-Site Scripting (XSS)")
                    suspicious_count += 1
                    break

            for pat in cls.TRAVERSAL_PATTERNS:
                if re.search(pat, line):
                    attack_types.add("Directory Traversal / LFI")
                    suspicious_count += 1
                    break

        verdict = "HIGH" if len(attack_types) > 1 or suspicious_count >= 5 else "MEDIUM" if suspicious_count > 0 else "LOW"

        return LogAnalysisSummary(
            total_lines=total_lines,
            suspicious_events_count=suspicious_count,
            attack_types_detected=list(attack_types),
            source_ips=list(source_ips)[:10],
            failed_logins=failed_logins[:10],
            status_code_distribution=status_codes,
            summary_verdict=verdict,
        )


log_analyzer = LogAnalyzer()
