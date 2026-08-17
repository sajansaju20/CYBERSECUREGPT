"""
CyberSecureGPT CISA Known Exploited Vulnerabilities (KEV) Catalog Provider
"""

import time
from typing import Any, Dict, List, Optional
import httpx

from app.core.config import settings
from app.core.logger import logger
from app.threat_intel.base import BaseThreatIntelProvider
from app.threat_intel.models import ThreatIntelResult
from app.threat_intel.normalizer import ThreatIntelNormalizer


class CISAKEVProvider(BaseThreatIntelProvider):
    """Checks CVE indicators against the official CISA KEV active exploitation catalog."""

    FEED_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"

    def __init__(self):
        self._catalog: Dict[str, Dict[str, Any]] = {}
        self._last_fetched: float = 0.0
        self._catalog_ttl = 86400  # 24 hours in seconds

    @property
    def name(self) -> str:
        return "cisa_kev"

    @property
    def supported_types(self) -> List[str]:
        return ["cve"]

    async def _ensure_catalog(self) -> None:
        """Fetch or refresh CISA KEV catalog if expired."""
        if self._catalog and (time.time() - self._last_fetched) < self._catalog_ttl:
            return

        try:
            async with httpx.AsyncClient(timeout=settings.THREAT_INTEL_HTTP_TIMEOUT) as client:
                response = await client.get(self.FEED_URL)
                if response.status_code == 200:
                    data = response.json()
                    vulnerabilities = data.get("vulnerabilities", [])
                    self._catalog = {item.get("cveID", "").upper(): item for item in vulnerabilities if item.get("cveID")}
                    self._last_fetched = time.time()
                    logger.info(f"[CISA_KEV] Loaded {len(self._catalog)} known exploited vulnerabilities")
        except Exception as exc:
            logger.warning(f"[CISA_KEV] Catalog refresh failed: {exc}")

    async def lookup(self, indicator: str, indicator_type: str = "cve") -> ThreatIntelResult:
        cve_id = indicator.strip().upper()
        await self._ensure_catalog()

        if cve_id in self._catalog:
            item = self._catalog[cve_id]
            return ThreatIntelNormalizer.normalize_cisa_kev(cve_id, is_listed=True, details=item)

        return ThreatIntelNormalizer.normalize_cisa_kev(cve_id, is_listed=False)

    async def health(self) -> Dict[str, Any]:
        return {
            "provider": "cisa_kev",
            "status": "online",
            "cached_entries": len(self._catalog),
        }
