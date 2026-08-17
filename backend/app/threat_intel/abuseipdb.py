"""
CyberSecureGPT AbuseIPDB Provider
Provides IP address reputation and abuse confidence reporting.
"""

from typing import Any, Dict, List
import httpx

from app.core.config import settings
from app.core.logger import logger
from app.threat_intel.base import BaseThreatIntelProvider
from app.threat_intel.models import ThreatIntelResult
from app.threat_intel.normalizer import ThreatIntelNormalizer


class AbuseIPDBProvider(BaseThreatIntelProvider):
    """Asynchronous AbuseIPDB v2 REST API Connector."""

    BASE_URL = "https://api.abuseipdb.com/api/v2/check"

    @property
    def name(self) -> str:
        return "abuseipdb"

    @property
    def supported_types(self) -> List[str]:
        return ["ip", "ipv4", "ipv6"]

    async def lookup(self, indicator: str, indicator_type: str = "ip") -> ThreatIntelResult:
        ip = indicator.strip()

        if not settings.ABUSEIPDB_API_KEY:
            return ThreatIntelResult(
                indicator=ip,
                indicator_type=indicator_type,
                provider="abuseipdb",
                status="not_configured",
                threat_level="UNKNOWN",
                source="AbuseIPDB",
                error_message="AbuseIPDB API key is not configured.",
            )

        headers = {
            "Key": settings.ABUSEIPDB_API_KEY,
            "Accept": "application/json",
        }
        params = {"ipAddress": ip, "maxAgeInDays": "90"}

        try:
            async with httpx.AsyncClient(timeout=settings.THREAT_INTEL_HTTP_TIMEOUT) as client:
                response = await client.get(self.BASE_URL, headers=headers, params=params)

                if response.status_code == 200:
                    return ThreatIntelNormalizer.normalize_abuseipdb(ip, response.json())
                elif response.status_code == 429:
                    logger.warning(f"[AbuseIPDB] Rate limited for {ip}")
                    return ThreatIntelResult(
                        indicator=ip,
                        indicator_type=indicator_type,
                        provider="abuseipdb",
                        status="rate_limited",
                        threat_level="UNKNOWN",
                        source="AbuseIPDB",
                        error_message="AbuseIPDB rate limit exceeded.",
                    )
                elif response.status_code == 404:
                    return ThreatIntelResult(
                        indicator=ip,
                        indicator_type=indicator_type,
                        provider="abuseipdb",
                        status="not_found",
                        threat_level="LOW",
                        source="AbuseIPDB",
                    )
                else:
                    return ThreatIntelResult(
                        indicator=ip,
                        indicator_type=indicator_type,
                        provider="abuseipdb",
                        status="error",
                        threat_level="UNKNOWN",
                        source="AbuseIPDB",
                        error_message=f"HTTP {response.status_code}",
                    )

        except Exception as exc:
            logger.warning(f"[AbuseIPDB] Request failed for {ip}: {exc}")
            return ThreatIntelResult(
                indicator=ip,
                indicator_type=indicator_type,
                provider="abuseipdb",
                status="error",
                threat_level="UNKNOWN",
                source="AbuseIPDB",
                error_message=str(exc),
            )

    async def health(self) -> Dict[str, Any]:
        return {
            "provider": "abuseipdb",
            "status": "online" if settings.ABUSEIPDB_API_KEY else "not_configured",
            "api_key_configured": bool(settings.ABUSEIPDB_API_KEY),
        }
