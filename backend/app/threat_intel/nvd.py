"""
CyberSecureGPT NIST National Vulnerability Database (NVD) Provider
"""

from typing import Any, Dict, List
import httpx

from app.core.config import settings
from app.core.logger import logger
from app.threat_intel.base import BaseThreatIntelProvider
from app.threat_intel.models import ThreatIntelResult
from app.threat_intel.normalizer import ThreatIntelNormalizer


class NVDProvider(BaseThreatIntelProvider):
    """Asynchronous NVD 2.0 API Connector with rate-limit and API-key support."""

    BASE_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"

    @property
    def name(self) -> str:
        return "nvd"

    @property
    def supported_types(self) -> List[str]:
        return ["cve"]

    async def lookup(self, indicator: str, indicator_type: str = "cve") -> ThreatIntelResult:
        cve_id = indicator.strip().upper()
        headers = {}
        if settings.NVD_API_KEY:
            headers["apiKey"] = settings.NVD_API_KEY

        params = {"cveId": cve_id}

        try:
            async with httpx.AsyncClient(timeout=settings.THREAT_INTEL_HTTP_TIMEOUT) as client:
                response = await client.get(self.BASE_URL, params=params, headers=headers)

                if response.status_code == 200:
                    return ThreatIntelNormalizer.normalize_nvd(cve_id, response.json())
                elif response.status_code == 404:
                    return ThreatIntelResult(
                        indicator=cve_id,
                        indicator_type="cve",
                        provider="nvd",
                        status="not_found",
                        threat_level="UNKNOWN",
                        source="NIST NVD",
                    )
                elif response.status_code == 429:
                    logger.warning("[NVD] Rate limit encountered")
                    return ThreatIntelResult(
                        indicator=cve_id,
                        indicator_type="cve",
                        provider="nvd",
                        status="rate_limited",
                        threat_level="UNKNOWN",
                        source="NIST NVD",
                        error_message="NVD rate limit reached. Please retry in a few seconds.",
                    )
                else:
                    return ThreatIntelResult(
                        indicator=cve_id,
                        indicator_type="cve",
                        provider="nvd",
                        status="error",
                        threat_level="UNKNOWN",
                        source="NIST NVD",
                        error_message=f"HTTP {response.status_code}",
                    )

        except Exception as exc:
            logger.warning(f"[NVD] Lookup failed for {cve_id}: {exc}")
            return ThreatIntelResult(
                indicator=cve_id,
                indicator_type="cve",
                provider="nvd",
                status="error",
                threat_level="UNKNOWN",
                source="NIST NVD",
                error_message=str(exc),
            )

    async def health(self) -> Dict[str, Any]:
        return {
            "provider": "nvd",
            "status": "online",
            "api_key_configured": bool(settings.NVD_API_KEY),
        }
