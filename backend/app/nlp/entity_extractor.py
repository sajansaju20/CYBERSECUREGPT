"""
CyberSecureGPT Entity Extractor
Extracts security tools, Linux commands, vulnerability classes, and file artifacts without external AI dependencies.
"""

import re
from typing import List
from app.nlp.intent_types import ExtractedEntity


class EntityExtractor:
    """Deterministic entity recognition for cybersecurity terminology, tools, commands, and artifacts."""

    # Security CLI Tools and Linux Commands
    SECURITY_TOOLS = {
        "nmap": "nmap",
        "tcpdump": "tcpdump",
        "wireshark": "wireshark",
        "tshark": "tshark",
        "grep": "grep",
        "netstat": "netstat",
        "ss": "ss",
        "iptables": "iptables",
        "nftables": "nftables",
        "ufw": "ufw",
        "chmod": "chmod",
        "chown": "chown",
        "curl": "curl",
        "wget": "wget",
        "dig": "dig",
        "nslookup": "nslookup",
        "traceroute": "traceroute",
        "hydra": "hydra",
        "gobuster": "gobuster",
        "ffuf": "ffuf",
        "dirb": "dirb",
        "sqlmap": "sqlmap",
        "nikto": "nikto",
        "snort": "snort",
        "suricata": "suricata",
        "zeek": "zeek",
        "metasploit": "metasploit",
        "msfconsole": "metasploit",
        "gdb": "gdb",
        "radare2": "radare2",
        "r2": "radare2",
        "ghidra": "ghidra",
        "jadx": "jadx",
        "apktool": "apktool",
        "mobsf": "mobsf",
        "binwalk": "binwalk",
        "strings": "strings",
        "volatility": "volatility",
        "hashcat": "hashcat",
        "john": "john the ripper",
        "burp": "burp suite",
        "burpsuite": "burp suite",
        "masscan": "masscan",
        "socat": "socat",
        "netcat": "netcat",
        "nc": "netcat",
    }

    # Vulnerability Classes and Security Concepts
    VULNERABILITY_CONCEPTS = {
        "sql injection": "SQL Injection (CWE-89)",
        "sqli": "SQL Injection (CWE-89)",
        "xss": "Cross-Site Scripting (CWE-79)",
        "cross site scripting": "Cross-Site Scripting (CWE-79)",
        "cross-site scripting": "Cross-Site Scripting (CWE-79)",
        "csrf": "Cross-Site Request Forgery (CWE-352)",
        "cross-site request forgery": "Cross-Site Request Forgery (CWE-352)",
        "ssrf": "Server-Side Request Forgery (CWE-918)",
        "server side request forgery": "Server-Side Request Forgery (CWE-918)",
        "idor": "Insecure Direct Object Reference (CWE-639)",
        "rce": "Remote Code Execution (CWE-94)",
        "remote code execution": "Remote Code Execution (CWE-94)",
        "buffer overflow": "Buffer Overflow (CWE-119)",
        "bof": "Buffer Overflow (CWE-119)",
        "lfi": "Local File Inclusion (CWE-98)",
        "rfi": "Remote File Inclusion (CWE-98)",
        "path traversal": "Path Traversal (CWE-22)",
        "directory traversal": "Path Traversal (CWE-22)",
        "zero-day": "Zero-Day Vulnerability",
        "zero day": "Zero-Day Vulnerability",
        "privilege escalation": "Privilege Escalation (CWE-269)",
        "privesc": "Privilege Escalation (CWE-269)",
        "authentication bypass": "Authentication Bypass (CWE-287)",
        "deserialization": "Insecure Deserialization (CWE-502)",
        "phishing": "Phishing Attack",
        "spear phishing": "Spear Phishing",
        "ransomware": "Ransomware",
        "malware": "Malicious Software",
        "rootkit": "Rootkit",
        "trojan": "Trojan Horse",
        "botnet": "Botnet",
        "mitm": "Man-In-The-Middle Attack",
        "man-in-the-middle": "Man-In-The-Middle Attack",
        "ddos": "Distributed Denial of Service",
        "dos": "Denial of Service",
    }

    # Cyber File Artifact Extensions
    FILE_EXTENSIONS = re.compile(
        r"\b[a-zA-Z0-9_\-]+\.(apk|pcap|pcapng|exe|elf|dll|so|dex|smali|log|syslog|json|xml|sh|py|c|cpp|go|bin|raw|dmp)\b",
        re.IGNORECASE,
    )

    @classmethod
    def extract(cls, text: str) -> List[ExtractedEntity]:
        """
        Extract tools, commands, vulnerability classes, and file artifacts from text.
        """
        if not text:
            return []

        entities: List[ExtractedEntity] = []
        normalized_text = f" {text.lower()} "
        seen = set()

        # 1. Extract Tools / Commands
        for tool, canonical in cls.SECURITY_TOOLS.items():
            pattern = rf"\b{re.escape(tool)}\b"
            if re.search(pattern, normalized_text):
                if canonical not in seen:
                    seen.add(canonical)
                    entities.append(
                        ExtractedEntity(
                            type="tool",
                            value=tool,
                            normalized=canonical,
                        )
                    )

        # 2. Extract Vulnerability Concepts
        for vuln_key, canonical in cls.VULNERABILITY_CONCEPTS.items():
            pattern = rf"\b{re.escape(vuln_key)}\b"
            if re.search(pattern, normalized_text):
                if canonical not in seen:
                    seen.add(canonical)
                    entities.append(
                        ExtractedEntity(
                            type="vulnerability",
                            value=vuln_key,
                            normalized=canonical,
                        )
                    )

        # 3. Extract File Artifacts
        for match in cls.FILE_EXTENSIONS.finditer(text):
            filename = match.group(0)
            if filename.lower() not in seen:
                seen.add(filename.lower())
                entities.append(
                    ExtractedEntity(
                        type="file_artifact",
                        value=filename,
                        normalized=filename.lower(),
                    )
                )

        return entities
