"""
CyberSecureGPT Deterministic Intent Classification Rules
Evaluates extracted entities, IOCs, keyword signals, and syntax to determine intent with calibrated confidence.
"""

import re
from typing import List, Tuple
from app.nlp.intent_types import ExtractedEntity, ExtractedIOC, IntentType, ResponseStyle
from app.nlp.keywords import IntentKeywords


class IntentRules:
    """Rule engine for fast, hierarchical cybersecurity query classification."""

    @staticmethod
    def _matches_any_phrase(text: str, phrases: set) -> Tuple[bool, str]:
        """Check if any multi-word phrase or token appears in the normalized text."""
        for phrase in phrases:
            pattern = rf"\b{re.escape(phrase)}\b"
            if re.search(pattern, text):
                return True, phrase
        return False, ""

    @staticmethod
    def _has_depth_modifier(text: str) -> Tuple[bool, str]:
        """Detect if the user explicitly requested deep or comprehensive technical depth."""
        return IntentRules._matches_any_phrase(text, IntentKeywords.DEPTH_MODIFIERS)

    @staticmethod
    def _has_quick_question_starter(text: str) -> Tuple[bool, str]:
        """Detect if the user asked a concise definition or high-level concept question."""
        for pattern in IntentKeywords.QUICK_QUESTION_PATTERNS:
            if text.startswith(pattern) or re.search(rf"\b{re.escape(pattern)}\b", text):
                return True, pattern
        return False, ""

    @classmethod
    def evaluate(
        cls,
        raw_text: str,
        normalized_text: str,
        tokens: List[str],
        iocs: List[ExtractedIOC],
        entities: List[ExtractedEntity],
    ) -> Tuple[IntentType, float, ResponseStyle, List[str]]:
        """
        Evaluate classification rules against normalized input, tokens, extracted IOCs, and entities.
        Returns: (IntentType, confidence_score, ResponseStyle, matched_signals)
        """
        matched_signals: List[str] = []

        if not normalized_text:
            return IntentType.UNKNOWN, 0.0, ResponseStyle.ADAPTIVE, ["empty_input"]

        # =====================================================================
        # 1. GREETING & COURTESY FAST-PATH (Short single/few-token conversational)
        # =====================================================================
        if len(tokens) <= 4:
            matched, signal = cls._matches_any_phrase(normalized_text, IntentKeywords.GREETINGS)
            if matched:
                matched_signals.append(f"greeting_kw:{signal}")
                return IntentType.GREETING, 0.98, ResponseStyle.CONVERSATIONAL, matched_signals

            matched_st, signal_st = cls._matches_any_phrase(normalized_text, IntentKeywords.SMALL_TALK)
            if matched_st:
                matched_signals.append(f"small_talk_kw:{signal_st}")
                return IntentType.SMALL_TALK, 0.96, ResponseStyle.CONVERSATIONAL, matched_signals

        # Small talk check on general inputs
        matched_st, signal_st = cls._matches_any_phrase(normalized_text, IntentKeywords.SMALL_TALK)
        if matched_st and not iocs and len(entities) == 0:
            matched_signals.append(f"small_talk_kw:{signal_st}")
            return IntentType.SMALL_TALK, 0.92, ResponseStyle.CONVERSATIONAL, matched_signals

        # =====================================================================
        # 2. STANDALONE IOC DETECTION (Single raw IP, hash, CVE, URL entered directly)
        # =====================================================================
        if len(tokens) <= 5 and iocs and not any(k in normalized_text for k in ["explain", "what is", "teach"]):
            matched_signals.append(f"standalone_ioc:{iocs[0].type}={iocs[0].value}")
            return IntentType.THREAT_INTELLIGENCE, 0.95, ResponseStyle.THREAT_INTEL_REPORT, matched_signals

        # =====================================================================
        # 3. SPECIALIZED CYBERSECURITY MODULE SIGNALS
        # =====================================================================

        # 3A. APK Investigation
        matched_apk, signal_apk = cls._matches_any_phrase(normalized_text, IntentKeywords.APK_ANALYSIS)
        has_apk_file = any(e.type == "file_artifact" and e.value.endswith(".apk") for e in entities)
        if matched_apk or has_apk_file or "apk" in tokens:
            matched_signals.append(f"apk_signal:{signal_apk or 'apk_keyword'}")
            return IntentType.APK_ANALYSIS, 0.95, ResponseStyle.MOBILE_SECURITY_REPORT, matched_signals

        # 3B. SOC Auto-Patcher (Combination of fix/patch/remediate/secure + code/vulnerability/flaw)
        matched_patch, signal_patch = cls._matches_any_phrase(normalized_text, IntentKeywords.AUTOPATCH)
        patch_verbs = {"fix", "patch", "remediate", "secure", "harden", "repair", "mitigate"}
        patch_nouns = {"code", "snippet", "vulnerability", "vulnerable", "script", "flaw", "function", "sql injection", "xss"}
        has_patch_verb = any(v in tokens for v in patch_verbs)
        has_patch_noun = any(n in normalized_text for n in patch_nouns)
        if matched_patch or (has_patch_verb and has_patch_noun):
            matched_signals.append(f"autopatch_signal:{signal_patch or 'patch_action'}")
            return IntentType.AUTOPATCH, 0.94, ResponseStyle.CODE_REMEDIATION, matched_signals

        # 3C. Blind Spot Analyzer
        matched_bs, signal_bs = cls._matches_any_phrase(normalized_text, IntentKeywords.BLINDSPOT)
        has_blindspot_words = "blind spot" in normalized_text or "blindspot" in normalized_text or "blind spots" in normalized_text or ("missing" in tokens and "scan" in tokens)
        if matched_bs or has_blindspot_words:
            matched_signals.append(f"blindspot_signal:{signal_bs or 'blind_spot_phrase'}")
            return IntentType.BLINDSPOT, 0.93, ResponseStyle.GAP_ANALYSIS, matched_signals

        # 3D. CTF Mentor
        matched_ctf, signal_ctf = cls._matches_any_phrase(normalized_text, IntentKeywords.CTF)
        has_flag = "flag" in tokens and any(w in tokens for w in ["find", "get", "capture", "solve", "challenge"])
        if matched_ctf or has_flag or "ctf" in tokens:
            matched_signals.append(f"ctf_signal:{signal_ctf or 'flag_challenge'}")
            return IntentType.CTF, 0.95, ResponseStyle.GUIDED_INVESTIGATION, matched_signals

        # 3E. Linux & Security Command Advisor
        matched_cmd, signal_cmd = cls._matches_any_phrase(normalized_text, IntentKeywords.LINUX_COMMANDS)
        tool_entities = [e for e in entities if e.type == "tool"]
        has_cmd_words = any(w in tokens for w in ["command", "commands", "cli", "syntax", "flags", "options"])
        has_sys_target = any(w in normalized_text for w in ["port", "ports", "ip", "interface", "network", "process", "log", "logs", "service", "system", "file", "permissions", "user", "disk", "route", "socket", "inspect"])
        has_cmd_intent = any(w in normalized_text for w in ["how do i use", "how to use", "how to run", "show me commands", "give me commands", "commands to"])
        if matched_cmd or (tool_entities and (has_cmd_words or has_cmd_intent)) or (has_cmd_words and has_sys_target) or has_cmd_intent:
            matched_signals.append(f"linux_cmd_signal:{signal_cmd or 'tool_command_request'}")
            return IntentType.LINUX_COMMAND, 0.92, ResponseStyle.COMMAND_GUIDE, matched_signals

        # 3F. Threat Intelligence & CVEs
        matched_ti, signal_ti = cls._matches_any_phrase(normalized_text, IntentKeywords.THREAT_INTEL)
        has_cve_signal = "cve" in tokens or any(i.type == "cve" for i in iocs)
        if matched_ti or has_cve_signal or (iocs and any(w in normalized_text for w in ["lookup", "investigate", "check", "reputation", "virustotal", "abuseipdb", "shodan"])):
            matched_signals.append(f"threat_intel_signal:{signal_ti or 'cve_ioc_lookup'}")
            return IntentType.THREAT_INTELLIGENCE, 0.93, ResponseStyle.THREAT_INTEL_REPORT, matched_signals

        # 3G. Career Guidance
        matched_car, signal_car = cls._matches_any_phrase(normalized_text, IntentKeywords.CAREER)
        if matched_car:
            matched_signals.append(f"career_signal:{signal_car}")
            return IntentType.CAREER, 0.91, ResponseStyle.MENTORSHIP_GUIDE, matched_signals

        # 3H. Report Generation
        matched_rep, signal_rep = cls._matches_any_phrase(normalized_text, IntentKeywords.REPORT)
        has_report_request = ("report" in tokens or "summary" in tokens) and any(w in tokens for w in ["create", "generate", "write", "make", "compile", "findings"])
        if matched_rep or has_report_request:
            matched_signals.append(f"report_signal:{signal_rep or 'create_report_action'}")
            return IntentType.REPORT_GENERATION, 0.92, ResponseStyle.EXECUTIVE_REPORT, matched_signals

        # =====================================================================
        # 4. GENERAL CYBERSECURITY INVESTIGATION
        # =====================================================================
        matched_cyber, signal_cyber = cls._matches_any_phrase(normalized_text, IntentKeywords.CYBER_ANALYSIS)
        investigation_verbs = {"analyze", "investigate", "inspect", "triage", "audit", "find"}
        investigation_targets = {"log", "logs", "network", "traffic", "pcap", "output", "vulnerabilities", "malware", "system", "forensics"}
        has_inv_verb = any(v in tokens for v in investigation_verbs)
        has_inv_target = any(t in normalized_text for t in investigation_targets)
        if matched_cyber or (has_inv_verb and has_inv_target):
            matched_signals.append(f"cyber_investigation_signal:{signal_cyber or 'investigate_action'}")
            return IntentType.CYBERSECURITY_ANALYSIS, 0.88, ResponseStyle.STRUCTURED_ANALYSIS, matched_signals

        # =====================================================================
        # 5. DEPTH-AWARE QUESTION CLASSIFICATION
        # =====================================================================
        has_depth, depth_signal = cls._has_depth_modifier(normalized_text)
        has_quick, quick_signal = cls._has_quick_question_starter(normalized_text)

        # Explicit depth modifier takes precedence
        if has_depth:
            matched_signals.append(f"depth_modifier:{depth_signal}")
            return IntentType.DETAILED_EXPLANATION, 0.92, ResponseStyle.DETAILED, matched_signals

        if has_quick:
            matched_signals.append(f"quick_starter:{quick_signal}")
            return IntentType.QUICK_QUESTION, 0.89, ResponseStyle.CONCISE, matched_signals

        # If entities or vulnerabilities are present without depth modifiers, default to quick definition
        if any(e.type == "vulnerability" for e in entities) and len(tokens) <= 8:
            matched_signals.append("vulnerability_concept_query")
            return IntentType.QUICK_QUESTION, 0.82, ResponseStyle.CONCISE, matched_signals

        # =====================================================================
        # 6. UNKNOWN / GENERAL FALLBACK
        # =====================================================================
        confidence = 0.50 if (entities or iocs) else 0.35
        matched_signals.append("default_fallback")
        return IntentType.UNKNOWN, confidence, ResponseStyle.ADAPTIVE, matched_signals
