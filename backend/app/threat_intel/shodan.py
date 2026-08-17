"""
CyberSecureGPT Shodan Host Intelligence Provider
"""

from typing import Any, Dict, List
import httpx

from app.core.config import settings
from app.core.logger import logger
from app.threat_intel.base import BaseThreatIntelProvider
from app.threat_intel.models import ThreatIntelResult


class ShodanProvider(BaseThreatIntelProvider):
    """Asynchronous Shodan Host Intelligence API Connector."""

    BASE_URL = "https://api.shodan.io/shodan/host"

    @property
    def name(self) -> str:
        return "shodan"

    @property
    def supported_types(self) -> List[str]:
        return ["ip", "ipv4"]

    async def lookup(self, indicator: str, indicator_type: str = "ip") -> ThreatIntelResult:
        ip = indicator.strip()

        if not settings.SHODAN_API_KEY:
            return ThreatIntelResult(
                indicator=ip,
                indicator_type="ip",
                provider="shodan",
                status="not_configured",
                threat_level="UNKNOWN",
                source="Shodan",
                error_message="Shodan API key is not configured.",
            )

        url = f"{self.BASE_URL}/{ip}?key={settings.SHODAN_API_KEY}"

        try:
            async with httpx.AsyncClient(timeout=settings.THREAT_INTEL_HTTP_TIMEOUT) as client:
                response = await client.get(url)

                if response.status_code == 200:
                    data = response.json()
                    ports = data.get("ports", [])
                    vulns = data.get("vulns", [])
                    org = data.get("org", "Unknown")
                    os = data.get("os", "Unknown")

                    threat_level = "CRITICAL" if len(vulns) > 5 else "HIGH" if len(vulns) > 0 else "MEDIUM" if len(ports) > 10 else "LOW"

                    return ThreatIntelResult(
                        indicator=ip,
                        indicator_type="ip",
                        provider="shodan",
                        status="found",
                        threat_level=threat_level,
                        confidence_score=90,
                        data={
                            "open_ports": ports,
                            "vulnerabilities": vulns,
                            "organization": org,
                            "os": os,
                            "hostnames": data.get("hostnames", []),
                            "city": data.get("city"),
                            "country_name": data.get("country_name"),
                        },
                        references=[f"https://www.shodan.io/host/{ip}"],
                        source="Shodan Host Search",
                    )
                elif response.status_code == 404:
                    return ThreatIntelResult(
                        indicator=ip,
                        indicator_type="ip",
                        provider="shodan",
                        status="not_found",
                        threat_level="LOW",
                        source="Shodan",
                    )
                elif response.status_code == 429:
                    return ThreatIntelResult(
                        indicator=ip,
                        indicator_type="ip",
                        provider="shodan",
                        status="rate_limited",
                        threat_level="UNKNOWN",
                        source="Shodan",
                        error_message="Shodan query limit reached.",
                    )
                else:
                    return ThreatIntelResult(
                        indicator=ip,
                        indicator_type="ip",
                        provider="shodan",
                        status="error",
                        threat_level="UNKNOWN",
                        source="Shodan",
                        error_message=f"HTTP {response.status_code}",
                    )

        except Exception as exc:
            logger.warning(f"[Shodan] Request failed for {ip}: {exc}")
            return ThreatIntelResult(
                indicator=ip,
                indicator_type="ip",
                provider="shodan",
                status="error",
                threat_level="UNKNOWN",
                source="Shodan",
                error_message=str(exc),
            )

    async def health(self) -> Dict[str, Any]:
        return {
            "provider": "shodan",
            "status": "online" if settings.SHODAN_API_KEY else "not_configured",
            "api_key_configured": bool(settings.SHODAN_API_KEY),
        }
