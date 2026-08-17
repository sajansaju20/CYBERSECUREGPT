import re
from typing import Dict, List, Tuple


class IntentKeywords:
    """Static keyword table for fast pattern matching."""

    GREETING = {
        "hi", "hello", "hey", "good morning", "good afternoon", "good evening",
        "greetings", "welcome", "thanks", "thank you", "bye", "see you"
    }

    SMALL_TALK = {
        "how are you", "how's it going", "what's up", "how do you do",
        "how are things", "what are you doing", "who are you"
    }

    QUICK_QUESTION = {
        "what is", "what are", "who is", "when does", "where is",
        "why does", "how does", "can you", "is it", "do i need"
    }

    DETAILED_EXPLANATION = {
        "explain", "describe", "walk me through", "show me how",
        "detail", "in depth", "elaborate", "step by step"
    }

    BLIND_SPOT_ANALYZER = {
        "blind spot", "coverage gap", "missing control", "control gap",
        "attack surface", "exposure", "weakness", "security gap"
    }

    SOC_AUTO_PATCHER = {
        "auto patch", "patching", "remediate", "mitigate", "incident response",
        "containment", "isolate", "block", "patch", "fix the issue"
    }

    APK_INVESTIGATION = {
        "apk", "android app", "dex", "manifest", "smali", "package name",
        "reverse engineer", "apk analysis", "mobile malware"
    }

    THREAT_INTELLIGENCE = {
        "threat intel", "threat intelligence", "ioc", "indicator of compromise",
        "tactics", "techniques", "procedures", "ttp", "malware family",
        "campaign", "apt", "cti", "intel"
    }

    CTF_MENTOR = {
        "ctf", "capture the flag", "challenge", "pwn", "forensics", "crypto",
        "reverse engineering", "web challenge", "binary exploitation"
    }

    CAREER_GUIDANCE = {
        "career", "interview", "resume", "job", "roadmap", "salary",
        "mentor", "cybersecurity career", "break into"
    }

    REPORT_GENERATION = {
        "report", "summary report", "executive summary", "write a report",
        "documentation", "timeline", "incident report"
    }

    @classmethod
    def get_all(cls) -> Dict[str, set]:
        return {
            "greeting": cls.GREETING,
            "small_talk": cls.SMALL_TALK,
            "quick_question": cls.QUICK_QUESTION,
            "detailed_explanation": cls.DETAILED_EXPLANATION,
            "blind_spot_analyzer": cls.BLIND_SPOT_ANALYZER,
            "soc_auto_patcher": cls.SOC_AUTO_PATCHER,
            "apk_investigation": cls.APK_INVESTIGATION,
            "threat_intelligence": cls.THREAT_INTELLIGENCE,
            "ctf_mentor": cls.CTF_MENTOR,
            "career_guidance": cls.CAREER_GUIDANCE,
            "report_generation": cls.REPORT_GENERATION,
        }
