"""
CyberSecureGPT Keyword and Phrase Dictionaries for Traditional NLP
"""

from typing import Set


class IntentKeywords:
    """Pre-indexed keyword sets for deterministic intent matching."""

    # 1. Greetings
    GREETINGS: Set[str] = {
        "hi", "hello", "hey", "hii", "hiii", "heyy", "heyya",
        "good morning", "good afternoon", "good evening", "good day",
        "greetings", "salutations", "yo", "hola", "namaste",
        "thanks", "thank you", "thx", "ty", "bye", "goodbye", "see you", "cya",
    }

    # 2. Small Talk
    SMALL_TALK: Set[str] = {
        "how are you", "how are you doing", "how's it going", "hows it going",
        "what's up", "whats up", "what are you doing", "who are you",
        "what is your name", "what can you do", "tell me about yourself",
        "how do you do", "are you an ai", "who created you",
    }

    # 3. Depth Modifiers (Force DETAILED_EXPLANATION over QUICK_QUESTION)
    DEPTH_MODIFIERS: Set[str] = {
        "in detail", "in-detail", "in depth", "in-depth", "deep dive", "deepdive",
        "complete guide", "full guide", "teach me", "step by step", "step-by-step",
        "explain deeply", "deeply", "thoroughly", "comprehensively",
        "explain in detail", "advanced explanation", "comprehensive breakdown",
        "full tutorial", "comprehensive guide", "elaborate in detail", "detailed analysis",
        "masterclass", "thorough explanation", "detailed guide", "detailed explanation",
    }

    # 4. Quick Question Starters
    QUICK_QUESTION_PATTERNS: Set[str] = {
        "what is", "what are", "define", "definition of", "meaning of", "what does",
        "who is", "when does", "where is", "why does", "how does", "difference between",
        "what is the difference", "can you define", "briefly explain", "short summary of",
    }

    # 5. Blind Spot Analyzer
    BLINDSPOT: Set[str] = {
        "blind spot", "blindspot", "find blind spots", "blind spot analyzer",
        "missing in this scan", "what am i missing", "coverage gap", "nmap output",
        "siem log blind spot", "missing log source", "visibility gap", "attack surface gap",
    }

    # 6. SOC Auto-Patcher
    AUTOPATCH: Set[str] = {
        "auto patch", "autopatch", "patch this code", "fix this code", "fix vulnerable code",
        "remediate this", "remediation snippet", "secure this code", "fix this sql injection",
        "patch this xss", "harden this code", "vulnerability patch", "secure version of this",
    }

    # 7. APK Investigation
    APK_ANALYSIS: Set[str] = {
        "apk", "analyze this apk", "scan this apk", "inspect android application",
        "apk investigation", "mobile malware", "android malware", "decompile apk",
        "jadx", "mobsf", "android manifest", "smali", "apk analysis", "reverse engineer apk",
    }

    # 8. Threat Intelligence & IOC Lookup
    THREAT_INTEL: Set[str] = {
        "threat intel", "threat intelligence", "ioc lookup", "check this ip",
        "investigate this ip", "check threat intel", "virustotal", "abuseipdb",
        "shodan", "cve lookup", "latest vulnerabilities", "cisa kev", "mitre technique",
        "indicator of compromise", "threat report", "cve details",
    }

    # 9. CTF Mentor
    CTF: Set[str] = {
        "ctf", "capture the flag", "help me solve this ctf", "ctf challenge",
        "find the flag", "pwn challenge", "steganography challenge", "crypto ctf",
        "web challenge ctf", "binary exploitation ctf", "ctf hint", "ctf flag",
    }

    # 10. Linux & Security Commands
    LINUX_COMMANDS: Set[str] = {
        "linux command", "give me nmap commands", "how do i use tcpdump",
        "linux network commands", "show me grep commands", "iptables syntax",
        "bash command for", "terminal command", "tcpdump command", "wireshark filter",
        "nmap command", "command syntax", "cli command", "linux security commands",
    }

    # 11. Career Guidance
    CAREER: Set[str] = {
        "cybersecurity career", "career roadmap", "interview preparation",
        "how to become a soc analyst", "how to break into cyber", "oscp preparation",
        "security certifications", "ceh vs oscp", "cybersecurity resume", "job interview questions",
    }

    # 12. Report Generation
    REPORT: Set[str] = {
        "generate report", "incident report", "executive summary", "write a security report",
        "formal audit report", "security assessment report", "pentest report summary",
    }

    # 13. Cybersecurity General Investigation
    CYBER_ANALYSIS: Set[str] = {
        "analyze this log", "analyze log", "find vulnerabilities", "vulnerability assessment",
        "security audit", "penetration test", "investigate this network output", "incident response",
        "digital forensics", "malware analysis", "inspect this traffic", "triage this alert",
    }
