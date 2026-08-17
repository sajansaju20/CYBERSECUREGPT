"""
CyberSecureGPT Threat Intelligence Service
Orchestrates parallel provider lookups, caching, IOC type mapping, and threat correlation.
"""

import asyncio
from typing import Any, Dict, List, Optional
from app.core.logger import logger
from app.nlp.ioc_patterns import IOCPatterns
from app.threat_intel.abuseipdb import AbuseIPDBProvider
from app.threat_intel.base import BaseThreatIntelProvider
from app.threat_intel.cache import threat_intel_cache
from app.threat_intel.cisa_kev import CISAKEVProvider
from app.threat_intel.mitre import MITREProvider
from app.threat_intel.models import CorrelatedThreatReport, ThreatIntelResult
from app.threat_intel.nvd import NVDProvider
from app.threat_intel.shodan import ShodanProvider
from app.threat_intel.virustotal import VirusTotalProvider


class ThreatIntelService:
    """
    Core Threat Intelligence orchestration engine.
    Dispatches indicators to relevant providers, manages caching, and synthesizes unified reports.
    """

    def __init__(self):
        self.nvd = NVDProvider()
        self.cisa_kev = CISAKEVProvider()
        self.mitre = MITREProvider()
        self.abuseipdb = AbuseIPDBProvider()
        self.virustotal = VirusTotalProvider()
        self.shodan = ShodanProvider()

        self._providers: Dict[str, BaseThreatIntelProvider] = {
            "nvd": self.nvd,
            "cisa_kev": self.cisa_kev,
            "mitre": self.mitre,
            "abuseipdb": self.abuseipdb,
            "virustotal": self.virustotal,
            "shodan": self.shodan,
        }

    def detect_indicator_type(self, indicator: str) -> str:
        """Infer indicator type using deterministic IOC regex patterns."""
        cleaned = indicator.strip()
        iocs = IOCPatterns.extract_all(cleaned)
        if iocs:
            return iocs[0].type

        if cleaned.upper().startswith("T1") or "ATT&CK" in cleaned.upper():
            return "mitre"

        return "unknown"

    def _select_providers(self, indicator_type: str) -> List[BaseThreatIntelProvider]:
        """Select only relevant providers for the given indicator type."""
        norm_type = indicator_type.lower()
        if norm_type == "cve":
            return [self.nvd, self.cisa_kev]
        elif norm_type in ["ip", "ipv4", "ipv6"]:
            return [self.abuseipdb, self.virustotal, self.shodan]
        elif norm_type == "domain":
            return [self.virustotal]
        elif norm_type in ["hash", "md5", "sha1", "sha256"]:
            return [self.virustotal]
        elif norm_type in ["mitre", "technique"]:
            return [self.mitre]
        else:
            return [self.virustotal]

    async def _query_single_provider(
        self,
        provider: BaseThreatIntelProvider,
        indicator: str,
        indicator_type: str,
    ) -> ThreatIntelResult:
        """Query a single provider with cache lookup and error isolation."""
        # 1. Check Cache
        cached = threat_intel_cache.get(provider.name, indicator)
        if cached:
            return cached

        # 2. Network / Provider Lookup
        try:
            logger.info(f"[THREAT] provider={provider.name} indicator={indicator} status=started")
            result = await provider.lookup(indicator, indicator_type)
            # Store in cache if status is found or not_found
            if result.status in ["found", "not_found"]:
                threat_intel_cache.set(provider.name, indicator, result)
            return result
        except Exception as exc:
            logger.error(f"[THREAT] provider={provider.name} error={exc}")
            return ThreatIntelResult(
                indicator=indicator,
                indicator_type=indicator_type,
                provider=provider.name,
                status="error",
                threat_level="UNKNOWN",
                error_message=str(exc),
            )

    async def lookup(
        self,
        indicator: str,
        indicator_type: Optional[str] = None,
    ) -> CorrelatedThreatReport:
        """
        Lookup indicator across all relevant providers and correlate findings.
        """
        cleaned_indicator = indicator.strip()
        detected_type = indicator_type or self.detect_indicator_type(cleaned_indicator)
        target_providers = self._select_providers(detected_type)

        logger.info(f"[THREAT] indicator={cleaned_indicator} type={detected_type} providers={[p.name for p in target_providers]}")

        # Parallel asynchronous execution
        tasks = [
            self._query_single_provider(p, cleaned_indicator, detected_type)
            for p in target_providers
        ]
        results: List[ThreatIntelResult] = await asyncio.gather(*tasks)

        # Threat Correlation & Synthesis
        return self._correlate_results(cleaned_indicator, detected_type, results)

    def _correlate_results(
        self,
        indicator: str,
        indicator_type: str,
        results: List[ThreatIntelResult],
    ) -> CorrelatedThreatReport:
        """Synthesize multiple provider results into a unified CorrelatedThreatReport."""
        found_results = [r for r in results if r.status == "found"]
        cisa_kev_listed = any(r.provider == "cisa_kev" and r.data.get("is_actively_exploited") for r in results)

        # Determine overall threat level
        severity_rank = {"CRITICAL": 5, "HIGH": 4, "MEDIUM": 3, "LOW": 2, "INFORMATIONAL": 1, "UNKNOWN": 0}
        max_severity = "UNKNOWN"
        max_rank = 0
        max_confidence = 0

        for r in found_results:
            rank = severity_rank.get(r.threat_level.upper(), 0)
            if rank > max_rank:
                max_rank = rank
                max_severity = r.threat_level.upper()
            if r.confidence_score > max_confidence:
                max_confidence = r.confidence_score

        if cisa_kev_listed:
            max_severity = "CRITICAL"
            max_confidence = 100

        # Construct summary string
        if not found_results:
            summary = f"No malicious activity or known vulnerabilities found across {len(results)} queried providers for {indicator}."
        else:
            provider_names = [r.provider.upper() for r in found_results]
            summary = f"Threat intelligence detected for {indicator} across {', '.join(provider_names)}. Overall Severity: {max_severity}."

        tags = [indicator_type]
        if cisa_kev_listed:
            tags.append("CISA_KEV_EXPLOITED")
        if max_severity in ["HIGH", "CRITICAL"]:
            tags.append("HIGH_RISK")

        return CorrelatedThreatReport(
            indicator=indicator,
            indicator_type=indicator_type,
            overall_threat_level=max_severity,
            max_confidence=max_confidence,
            providers_queried=[p.name for p in self._select_providers(indicator_type)],
            results=results,
            summary=summary,
            cisa_kev_listed=cisa_kev_listed,
            tags=tags,
        )

    async def health(self) -> Dict[str, Any]:
        """Check health of all registered threat intelligence providers."""
        health_tasks = [provider.health() for provider in self._providers.values()]
        statuses = await asyncio.gather(*health_tasks)
        return {
            "service": "threat_intel",
            "status": "online",
            "providers": statuses,
        }


# Global threat intelligence service instance
threat_intel_service = ThreatIntelService()
