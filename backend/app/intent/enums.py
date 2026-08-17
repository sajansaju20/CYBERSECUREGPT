from enum import Enum


class IntentCategory(str, Enum):
    GREETING = "greeting"
    SMALL_TALK = "small_talk"
    QUICK_QUESTION = "quick_question"
    DETAILED_EXPLANATION = "detailed_explanation"
    BLIND_SPOT_ANALYZER = "blind_spot_analyzer"
    SOC_AUTO_PATCHER = "soc_auto_patcher"
    APK_INVESTIGATION = "apk_investigation"
    THREAT_INTELLIGENCE = "threat_intelligence"
    CTF_MENTOR = "ctf_mentor"
    CAREER_GUIDANCE = "career_guidance"
    REPORT_GENERATION = "report_generation"
    UNKNOWN = "unknown"
