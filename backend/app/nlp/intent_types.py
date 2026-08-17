"""
CyberSecureGPT Intent Types, Enums, and Result Schemas
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class IntentType(str, Enum):
    """Strongly-typed cybersecurity intent categories."""

    GREETING = "GREETING"
    SMALL_TALK = "SMALL_TALK"
    QUICK_QUESTION = "QUICK_QUESTION"
    DETAILED_EXPLANATION = "DETAILED_EXPLANATION"
    CYBERSECURITY_ANALYSIS = "CYBERSECURITY_ANALYSIS"
    BLINDSPOT = "BLINDSPOT"
    AUTOPATCH = "AUTOPATCH"
    APK_ANALYSIS = "APK_ANALYSIS"
    THREAT_INTELLIGENCE = "THREAT_INTELLIGENCE"
    CTF = "CTF"
    LINUX_COMMAND = "LINUX_COMMAND"
    RAG_QUERY = "RAG_QUERY"
    CAREER = "CAREER"
    REPORT_GENERATION = "REPORT_GENERATION"
    UNKNOWN = "UNKNOWN"


class ResponseStyle(str, Enum):
    """Target output style metadata for downstream agents and prompt generation."""

    CONVERSATIONAL = "conversational"
    CONCISE = "concise"
    DETAILED = "detailed"
    STRUCTURED_ANALYSIS = "structured_analysis"
    GAP_ANALYSIS = "gap_analysis"
    CODE_REMEDIATION = "code_remediation"
    MOBILE_SECURITY_REPORT = "mobile_security_report"
    THREAT_INTEL_REPORT = "threat_intel_report"
    GUIDED_INVESTIGATION = "guided_investigation"
    COMMAND_GUIDE = "command_guide"
    GROUNDED_RESPONSE = "grounded_response"
    MENTORSHIP_GUIDE = "mentorship_guide"
    EXECUTIVE_REPORT = "executive_report"
    ADAPTIVE = "adaptive"


class ExtractedIOC(BaseModel):
    """Extracted Indicator of Compromise."""

    type: str = Field(..., description="ipv4 | ipv6 | domain | url | md5 | sha1 | sha256 | cve | email | mitre")
    value: str = Field(..., description="Raw indicator string")
    context: Optional[str] = Field(default=None, description="Surrounding context if any")


class ExtractedEntity(BaseModel):
    """Extracted cybersecurity entity (tool, command, vulnerability, file)."""

    type: str = Field(..., description="command | tool | vulnerability | file_artifact | protocol | concept")
    value: str = Field(..., description="Extracted entity name")
    normalized: Optional[str] = Field(default=None, description="Normalized canonical form")


class IntentResult(BaseModel):
    """Structured output from the deterministic Traditional NLP classifier."""

    intent: IntentType
    confidence: float = Field(..., ge=0.0, le=1.0)
    response_style: str
    entities: List[ExtractedEntity] = Field(default_factory=list)
    iocs: List[ExtractedIOC] = Field(default_factory=list)
    matched_signals: List[str] = Field(default_factory=list)
    processing_time_ms: float = Field(..., description="Actual measured classifier execution duration in milliseconds")
    raw_input: str
    normalized_input: str
