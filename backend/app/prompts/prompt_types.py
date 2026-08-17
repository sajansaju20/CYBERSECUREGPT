from enum import Enum


class PromptType(str, Enum):
    GENERAL = "general"
    IOC = "ioc"
    CVE = "cve"
    PDF = "pdf"
    PHISHING = "phishing"
    MALWARE = "malware"
    CAREER = "career"
    CTF = "ctf"