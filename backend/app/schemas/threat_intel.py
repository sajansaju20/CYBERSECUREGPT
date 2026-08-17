"""
Threat Intelligence Request and Response Schemas
"""

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class IOCSearchRequest(BaseModel):
    indicator: str = Field(..., min_length=1, description="IOC indicator (IP, domain, hash, CVE, URL)")
    ioc_type: Optional[str] = Field(default=None, description="IP | DOMAIN | HASH | CVE | URL")


class CVEData(BaseModel):
    cve_id: str
    description: str
    cvss_score: Optional[float] = None
    severity: str = "UNKNOWN"
    affected_products: List[str] = Field(default_factory=list)
    cisa_kev_listed: bool = False
    mitre_techniques: List[str] = Field(default_factory=list)
    published_date: Optional[str] = None
    references: List[str] = Field(default_factory=list)


class IPReport(BaseModel):
    ip_address: str
    abuse_confidence_score: Optional[int] = None
    country_code: Optional[str] = None
    isp: Optional[str] = None
    domain: Optional[str] = None
    is_malicious: bool = False
    reports_count: int = 0
    tags: List[str] = Field(default_factory=list)


class DomainReport(BaseModel):
    domain: str
    registrar: Optional[str] = None
    created_date: Optional[str] = None
    ip_addresses: List[str] = Field(default_factory=list)
    categories: List[str] = Field(default_factory=list)
    risk_level: str = "LOW"


class HashReport(BaseModel):
    hash_value: str
    hash_type: str = "SHA256"
    malicious_votes: int = 0
    total_scans: int = 0
    threat_classification: Optional[str] = None
    is_malicious: bool = False


class ThreatIntelResponse(BaseModel):
    success: bool = True
    ioc: str
    ioc_type: str
    threat_level: str = "LOW"
    confidence_score: int = 0
    source: str = "Local Engine / Normalized Feeds"
    summary: str
    mitre_technique: Optional[str] = None
    mitre_id: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    raw_data: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
