"""
CyberSecureGPT APK Analysis Models and Schemas
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class APKPermission(BaseModel):
    name: str
    is_dangerous: bool = False
    description: Optional[str] = None


class APKAnalysisReport(BaseModel):
    """Normalized Mobile Security / APK static analysis findings."""

    file_name: str
    file_size_bytes: int
    sha256: str
    package_name: Optional[str] = "Unknown"
    version_name: Optional[str] = None
    version_code: Optional[str] = None
    min_sdk: Optional[str] = None
    target_sdk: Optional[str] = None

    permissions: List[str] = Field(default_factory=list)
    dangerous_permissions: List[str] = Field(default_factory=list)
    activities: List[str] = Field(default_factory=list)
    services: List[str] = Field(default_factory=list)
    receivers: List[str] = Field(default_factory=list)
    providers: List[str] = Field(default_factory=list)
    exported_components: List[str] = Field(default_factory=list)

    hardcoded_secrets: List[Dict[str, str]] = Field(default_factory=list)
    network_endpoints: List[str] = Field(default_factory=list)
    cleartext_traffic_permitted: Optional[bool] = None

    risk_score: int = Field(default=0, ge=0, le=100)
    risk_verdict: str = Field(default="LOW", description="LOW | MEDIUM | HIGH | CRITICAL")
    risk_factors: List[str] = Field(default_factory=list)
    tools_used: List[str] = Field(default_factory=list)

    status: str = Field(default="completed", description="completed | partial | failed")
    error_message: Optional[str] = None
    analyzed_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
