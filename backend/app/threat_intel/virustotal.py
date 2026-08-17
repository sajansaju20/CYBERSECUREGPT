"""
CyberSecureGPT VirusTotal v3 Threat Intelligence Provider
"""

from typing import Any, Dict, List
import httpx

from app.core.config import settings
from app.core.logger import logger
from app.threat_intel.base import BaseThreatIntelProvider
from app.threat_intel.models import ThreatIntelResult
from app.threat_intel.normalizer import ThreatIntelNormalizer


class VirusTotalProvider(BaseThreatIntelProvider):
    """Asynchronous VirusTotal v3 API Connector."""

    BASE_URL = "https://www.virustotal.com/api/v3"

    @property
    def name(self) -> str:
        return "virustotal"

    @property
    def supported_types(self) -> List[str]:
        return ["ip", "ipv4", "ipv6", "domain", "hash", "md5", "sha1", "sha256", "url"]

    def _get_endpoint(self, indicator: str, indicator_type: str) -> str:
        normalized_type = indicator_type.lower()
        if normalized_type in ["ip", "ipv4", "ipv6"]:
            return f"{self.BASE_URL}/ip_addresses/{indicator}"
        elif normalized_type in ["domain"]:
            return f"{self.BASE_URL}/domains/{indicator}"
        elif normalized_type in ["hash", "md5", "sha1", "sha256"]:
            return f"{self.BASE_URL}/files/{indicator}"
        else:
            return f"{self.BASE_URL}/ip_addresses/{indicator}"

    async def lookup(self, indicator: str, indicator_type: str) -> ThreatIntelResult:
        cleaned_indicator = indicator.strip()

        if not settings.VIRUSTOTAL_API_KEY:
            return ThreatIntelResult(
                indicator=cleaned_indicator,
                indicator_type=indicator_type,
                provider="virustotal",
                status="not_configured",
                threat_level="UNKNOWN",
                source="VirusTotal",
                error_message="VirusTotal API key is not configured.",
            )

        headers = {
            "x-apikey": settings.VIRUSTOTAL_API_KEY,
            "Accept": "application/json",
        }
        url = self._get_endpoint(cleaned_indicator, indicator_type)

        try:
            async with httpx.AsyncClient(timeout=settings.THREAT_INTEL_HTTP_TIMEOUT) as client:
                response = await client.get(url, headers=headers)

                if response.status_code == 200:
                    return ThreatIntelNormalizer.normalize_virustotal(cleaned_indicator, indicator_type, response.json())
                elif response.status_code == 404:
                    return ThreatIntelResult(
                        indicator=cleaned_indicator,
                        indicator_type=indicator_type,
                        provider="virustotal",
                        status="not_found",
                        threat_level="LOW",
                        source="VirusTotal",
                    )
                elif response.status_code == 429:
                    logger.warning(f"[VirusTotal] Rate limit exceeded for {cleaned_indicator}")
                    return ThreatIntelResult(
                        indicator=cleaned_indicator,
                        indicator_type=indicator_type,
                        provider="virustotal",
                        status="rate_limited",
                        threat_level="UNKNOWN",
                        source="VirusTotal",
                        error_message="VirusTotal quota exceeded. Please wait before retrying.",
                    )
                else:
                    return ThreatIntelResult(
                        indicator=cleaned_indicator,
                        indicator_type=indicator_type,
                        provider="virustotal",
                        status="error",
                        threat_level="UNKNOWN",
                        source="VirusTotal",
                        error_message=f"HTTP {response.status_code}",
                    )

        except Exception as exc:
            logger.warning(f"[VirusTotal] Request failed for {cleaned_indicator}: {exc}")
            return ThreatIntelResult(
                indicator=cleaned_indicator,
                indicator_type=indicator_type,
                provider="virustotal",
                status="error",
                threat_level="UNKNOWN",
                source="VirusTotal",
                error_message=str(exc),
            )

    async def health(self) -> Dict[str, Any]:
        return {
            "provider": "virustotal",
            "status": "online" if settings.VIRUSTOTAL_API_KEY else "not_configured",
            "api_key_configured": bool(settings.VIRUSTOTAL_API_KEY),
        }
