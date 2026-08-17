"""
CyberSecureGPT MITRE ATT&CK Knowledge Provider
Provides offline and structured lookup for MITRE ATT&CK enterprise techniques and tactics.
"""

from typing import Any, Dict, List, Optional
from app.threat_intel.base import BaseThreatIntelProvider
from app.threat_intel.models import ThreatIntelResult


class MITREProvider(BaseThreatIntelProvider):
    """Local, offline MITRE ATT&CK technique matrix knowledge base."""

    # Built-in high-confidence MITRE ATT&CK Enterprise Matrix
    TECHNIQUES: Dict[str, Dict[str, Any]] = {
        "T1059": {
            "name": "Command and Scripting Interpreter",
            "tactic": "Execution",
            "description": "Adversaries may abuse command and script interpreters to execute commands, scripts, or binaries.",
            "subtechniques": ["T1059.001 (PowerShell)", "T1059.003 (Windows Command Shell)", "T1059.004 (Unix Shell)", "T1059.006 (Python)"],
            "mitigations": ["Code signing", "Execution prevention", "Privileged account management", "Script blocking"],
        },
        "T1059.001": {
            "name": "Command and Scripting Interpreter: PowerShell",
            "tactic": "Execution",
            "description": "Adversaries may abuse PowerShell commands and scripts for execution and operational control.",
            "mitigations": ["Script Block Logging (EID 4104)", "Constrained Language Mode", "Execution Policy"],
        },
        "T1059.003": {
            "name": "Command and Scripting Interpreter: Windows Command Shell",
            "tactic": "Execution",
            "description": "Adversaries may abuse the Windows command shell (cmd.exe) to execute commands.",
            "mitigations": ["Process monitoring", "Disable cmd via GPO for standard users"],
        },
        "T1059.004": {
            "name": "Command and Scripting Interpreter: Unix Shell",
            "tactic": "Execution",
            "description": "Adversaries may abuse Unix shells (e.g., bash, sh) to execute arbitrary commands.",
            "mitigations": ["Auditd monitoring", "Restricted shells", "Sudo least privilege"],
        },
        "T1190": {
            "name": "Exploit Public-Facing Application",
            "tactic": "Initial Access",
            "description": "Adversaries may exploit vulnerabilities in Internet-facing software (e.g. SQLi, RCE, Deserialization).",
            "mitigations": ["Web Application Firewall (WAF)", "Regular vulnerability patching", "Network segmentation"],
        },
        "T1566": {
            "name": "Phishing",
            "tactic": "Initial Access",
            "description": "Adversaries may send phishing messages with malicious attachments or links to gain user credentials or access.",
            "mitigations": ["Email filtering & SPF/DKIM/DMARC", "Security awareness training", "MFA enforcement"],
        },
        "T1078": {
            "name": "Valid Accounts",
            "tactic": "Defense Evasion, Persistence, Privilege Escalation, Initial Access",
            "description": "Adversaries may obtain and abuse credentials of existing accounts as a stealthy entry or persistence vector.",
            "mitigations": ["Multi-Factor Authentication (MFA)", "Privileged Access Management (PAM)", "Account monitoring"],
        },
        "T1003": {
            "name": "OS Credential Dumping",
            "tactic": "Credential Access",
            "description": "Adversaries may attempt to dump credentials from memory (e.g. LSASS via Mimikatz) or SAM files.",
            "mitigations": ["Credential Guard", "LSA Protection (RunAsPPL)", "Restricted Admin Mode for RDP"],
        },
        "T1486": {
            "name": "Data Encrypted for Impact",
            "tactic": "Impact",
            "description": "Adversaries may encrypt data on target systems to interrupt availability and extort victims (Ransomware).",
            "mitigations": ["Immutable offsite backups", "Endpoint Detection and Response (EDR)", "Least privilege"],
        },
        "T1082": {
            "name": "System Information Discovery",
            "tactic": "Discovery",
            "description": "Adversaries may attempt to get detailed information about the operating system and hardware.",
            "mitigations": ["Host-based process telemetry", "Baseline deviation alerting"],
        },
    }

    @property
    def name(self) -> str:
        return "mitre"

    @property
    def supported_types(self) -> List[str]:
        return ["mitre", "technique"]

    async def lookup(self, indicator: str, indicator_type: str = "mitre") -> ThreatIntelResult:
        query = indicator.strip().upper()

        # Direct match on Technique ID
        if query in self.TECHNIQUES:
            tech = self.TECHNIQUES[query]
            return ThreatIntelResult(
                indicator=query,
                indicator_type="mitre",
                provider="mitre",
                status="found",
                threat_level="INFORMATIONAL",
                confidence_score=100,
                data={
                    "technique_id": query,
                    "name": tech["name"],
                    "tactic": tech["tactic"],
                    "description": tech["description"],
                    "mitigations": tech.get("mitigations", []),
                    "subtechniques": tech.get("subtechniques", []),
                },
                references=[f"https://attack.mitre.org/techniques/{query.replace('.', '/')}/"],
                source="MITRE ATT&CK Enterprise Matrix",
            )

        # Search by name substring
        lower_query = indicator.lower()
        for tech_id, tech in self.TECHNIQUES.items():
            if lower_query in tech["name"].lower() or lower_query in tech["description"].lower():
                return ThreatIntelResult(
                    indicator=tech_id,
                    indicator_type="mitre",
                    provider="mitre",
                    status="found",
                    threat_level="INFORMATIONAL",
                    confidence_score=90,
                    data={
                        "technique_id": tech_id,
                        "name": tech["name"],
                        "tactic": tech["tactic"],
                        "description": tech["description"],
                        "mitigations": tech.get("mitigations", []),
                    },
                    references=[f"https://attack.mitre.org/techniques/{tech_id.replace('.', '/')}/"],
                    source="MITRE ATT&CK Enterprise Matrix",
                )

        return ThreatIntelResult(
            indicator=indicator,
            indicator_type="mitre",
            provider="mitre",
            status="not_found",
            threat_level="UNKNOWN",
            source="MITRE ATT&CK",
        )

    async def health(self) -> Dict[str, Any]:
        return {
            "provider": "mitre",
            "status": "online",
            "indexed_techniques": len(self.TECHNIQUES),
        }
