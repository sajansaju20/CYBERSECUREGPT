"""
CyberSecureGPT Threat Intelligence Router
Endpoints for IOC reputation, CVE lookups, MITRE techniques, and provider health.
"""

from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.threat_intel.models import CorrelatedThreatReport
from app.threat_intel.service import threat_intel_service
from app.utils.timing import ExecutionTimer

router = APIRouter(prefix="/api/threat-intel", tags=["Threat Intelligence"])


class ThreatLookupRequest(BaseModel):
    indicator: Optional[str] = Field(default=None, description="Target IP, Domain, Hash, URL, CVE, or MITRE Technique")
    indicator_type: Optional[str] = Field(default=None, description="Optional type hint: ip | cve | hash | domain | url | mitre")
    cve_id: Optional[str] = Field(default=None, description="Alias for CVE identifier (e.g. CVE-2021-44228)")
    ioc: Optional[str] = Field(default=None, description="Alias for IOC identifier (e.g. 192.168.1.1)")

    def get_indicator(self) -> str:
        target = self.indicator or self.cve_id or self.ioc
        if not target:
            raise ValueError("An indicator, cve_id, or ioc string must be provided.")
        return target.strip()


@router.get("/health", summary="Check Threat Intelligence provider health")
async def get_threat_intel_health() -> Dict[str, Any]:
    return await threat_intel_service.health()


@router.post("/lookup", response_model=CorrelatedThreatReport, summary="Unified Threat Intelligence Lookup")
async def lookup_indicator(request: ThreatLookupRequest) -> CorrelatedThreatReport:
    timer = ExecutionTimer()
    target = request.get_indicator()
    with timer.measure("threat_lookup"):
        report = await threat_intel_service.lookup(
            indicator=target,
            indicator_type=request.indicator_type,
        )
    return report


@router.post("/cve", response_model=CorrelatedThreatReport, summary="CVE Vulnerability Lookup")
async def lookup_cve(request: ThreatLookupRequest) -> CorrelatedThreatReport:
    target = request.get_indicator()
    return await threat_intel_service.lookup(
        indicator=target,
        indicator_type="cve",
    )


@router.post("/ioc", response_model=CorrelatedThreatReport, summary="IOC Reputation Lookup")
async def lookup_ioc(request: ThreatLookupRequest) -> CorrelatedThreatReport:
    target = request.get_indicator()
    return await threat_intel_service.lookup(
        indicator=target,
        indicator_type=request.indicator_type,
    )
