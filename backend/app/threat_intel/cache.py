"""
CyberSecureGPT Threat Intelligence In-Memory TTL Cache
"""

import time
from typing import Dict, Optional, Tuple
from app.core.config import settings
from app.core.logger import logger
from app.threat_intel.models import ThreatIntelResult


class ThreatIntelCache:
    """
    Lightweight, thread-safe in-memory cache with configurable TTL.
    Prevents redundant external network lookups for identical IOC indicators.
    """

    def __init__(self, default_ttl: Optional[int] = None):
        self.default_ttl = default_ttl or settings.THREAT_INTEL_CACHE_TTL
        self._cache: Dict[str, Tuple[ThreatIntelResult, float]] = {}

    def _make_key(self, provider: str, indicator: str) -> str:
        return f"{provider.lower()}:{indicator.strip().lower()}"

    def get(self, provider: str, indicator: str) -> Optional[ThreatIntelResult]:
        """Retrieve result if present and not expired."""
        key = self._make_key(provider, indicator)
        if key in self._cache:
            result, expire_at = self._cache[key]
            if time.time() < expire_at:
                logger.debug(f"[CACHE] Hit for {key}")
                return result
            else:
                # Expired
                del self._cache[key]
        return None

    def set(
        self,
        provider: str,
        indicator: str,
        result: ThreatIntelResult,
        ttl: Optional[int] = None,
    ) -> None:
        """Store result with expiration timestamp."""
        key = self._make_key(provider, indicator)
        expire_at = time.time() + (ttl or self.default_ttl)
        self._cache[key] = (result, expire_at)
        logger.debug(f"[CACHE] Set {key} (TTL: {ttl or self.default_ttl}s)")

    def clear(self) -> None:
        """Clear all cached entries."""
        self._cache.clear()


# Global cache instance
threat_intel_cache = ThreatIntelCache()
