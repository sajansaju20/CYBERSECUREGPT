"""
CyberSecureGPT Threat Intelligence Data Models and Schemas
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ThreatIntelResult(BaseModel):
    """Normalized threat intelligence finding from a specific provider."""

    indicator: str
    indicator_type: str = Field(..., description="cve | ip | domain | url | hash | mitre")
    provider: str
    status: str = Field(..., description="found | not_found | not_configured | rate_limited | error")
    threat_level: str = Field(default="UNKNOWN", description="CRITICAL | HIGH | MEDIUM | LOW | INFORMATIONAL | UNKNOWN")
    confidence_score: int = Field(default=0, ge=0, le=100)
    data: Dict[str, Any] = Field(default_factory=dict)
    references: List[str] = Field(default_factory=list)
    retrieved_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    source: str = "Local Engine"
    error_message: Optional[str] = None


class CorrelatedThreatReport(BaseModel):
    """Unified threat intelligence report synthesized across all relevant providers."""

    indicator: str
    indicator_type: str
    overall_threat_level: str = "UNKNOWN"
    max_confidence: int = 0
    providers_queried: List[str] = Field(default_factory=list)
    results: List[ThreatIntelResult] = Field(default_factory=list)
    summary: str
    mitre_techniques: List[str] = Field(default_factory=list)
    cisa_kev_listed: bool = False
    tags: List[str] = Field(default_factory=list)
    retrieved_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
