"""
Cybersecurity Analysis Schemas (BlindSpot, AutoPatch, APK, Vision)
"""

from typing import List, Optional
from pydantic import BaseModel, Field


# ==========================================================
# Blind Spot Analyzer Schemas
# ==========================================================

class BlindSpotRequest(BaseModel):
    log_data: str = Field(..., min_length=1, description="Raw log data, SIEM dump, or system configuration")


class BlindSpotResponse(BaseModel):
    success: bool = True
    analysis: str
    blind_spots_found: List[str]
    next_command: str
    severity: Optional[str] = "HIGH"
    evidence: Optional[str] = None
    why_it_matters: Optional[str] = None


# ==========================================================
# SOC Auto-Patcher Schemas
# ==========================================================

class AutoPatchRequest(BaseModel):
    code_snippet: str = Field(..., min_length=1, description="Vulnerable source code snippet to harden")
    language: Optional[str] = None


class AutoPatchResponse(BaseModel):
    success: bool = True
    severity: str
    vulnerability_name: str
    explanation: str
    patched_code: str
    cwe: Optional[str] = None
    testing_recommendations: Optional[str] = None


# ==========================================================
# APK Investigation Schemas
# ==========================================================

class APKAnalysisRequest(BaseModel):
    package_name: Optional[str] = None
    manifest_xml: Optional[str] = None


class APKAnalysisResponse(BaseModel):
    success: bool = True
    application_name: str
    package_name: Optional[str] = None
    risk_score: int = Field(default=0, ge=0, le=100)
    verdict: str = Field(default="SAFE", description="SAFE | SUSPICIOUS | MALICIOUS")
    permissions: List[str] = Field(default_factory=list)
    suspicious_components: List[str] = Field(default_factory=list)
    ai_analysis: str


# ==========================================================
# Vision & Document Chat Schemas
# ==========================================================

class VisionChatResponse(BaseModel):
    success: bool = True
    response: str
    filename: Optional[str] = None
