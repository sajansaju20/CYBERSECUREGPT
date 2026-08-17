"""
CyberSecureGPT Threat Intelligence Agent
Specializes in IOC enrichment, CVE triage, MITRE ATT&CK mapping, and threat actor profiling.
"""

from typing import Any, AsyncGenerator, Dict, List, Optional
from app.agents.base import BaseAgent
from app.nlp.intent_types import IntentType, ResponseStyle
from app.threat_intel.service import threat_intel_service


class ThreatIntelAgent(BaseAgent):
    """
    Cyber Threat Intelligence (CTI) specialist.
    Synthesizes intelligence across CVEs, IP reputations, file hashes, domains, and MITRE tactics.
    """

    @property
    def name(self) -> str:
        return "threat_intel"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [IntentType.THREAT_INTELLIGENCE]

    @property
    def system_prompt(self) -> str:
        return (
            "You are CyberSecureGPT's Cyber Threat Intelligence (CTI) Specialist.\n\n"
            "Objective: Triage Indicators of Compromise (IOCs), explain CVE severity, map MITRE ATT&CK techniques, and summarize threat actor campaigns.\n\n"
            "Output Structure:\n"
            "## Threat Intelligence Summary\n"
            "- **Indicator / CVE**: [Target IOC or CVE ID]\n"
            "- **Threat Level & Confidence**: [CRITICAL | HIGH | MEDIUM | LOW | INFORMATIONAL]\n"
            "- **MITRE ATT&CK Technique**: [e.g. T1059.001 - PowerShell]\n\n"
            "### Technical Analysis & Behavior\n"
            "- Explain the exploit mechanism, malware family behavior, or network reputation using only verified provider data.\n\n"
            "### Known Exploitation & CISA KEV Context\n"
            "- Discuss whether the vulnerability is actively exploited in the wild.\n\n"
            "### Defensive Mitigation & Detection Rules\n"
            "- Provide Snort/Suricata, YARA, or Sigma detection concepts and patching guidance.\n\n"
            "Rules:\n"
            "1. Only cite intelligence actually returned by threat providers. Never fabricate CVE numbers or technical CVSS scores.\n"
            "2. If a provider is not configured, state that clearly and provide defensive mitigation advice."
        )

    async def _enrich_context(self, message: str, memory_context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Fetch verified threat intelligence findings to inject into prompt context."""
        ctx = dict(memory_context or {})
        try:
            report = await threat_intel_service.lookup(message)
            ctx["threat_intel_report"] = {
                "indicator": report.indicator,
                "type": report.indicator_type,
                "overall_threat_level": report.overall_threat_level,
                "max_confidence": report.max_confidence,
                "summary": report.summary,
                "cisa_kev_listed": report.cisa_kev_listed,
                "results": [
                    {
                        "provider": r.provider,
                        "status": r.status,
                        "threat_level": r.threat_level,
                        "data": r.data,
                    }
                    for r in report.results
                ],
            }
        except Exception:
            pass
        return ctx

    async def handle(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[ResponseStyle] = None,
    ) -> str:
        enriched_context = await self._enrich_context(message, memory_context)
        prompt = self.build_prompt(
            message=message,
            history=history,
            memory_context=enriched_context,
            response_style=response_style,
        )
        return await self.llm.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
        )

    async def stream(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[ResponseStyle] = None,
    ) -> AsyncGenerator[str, None]:
        enriched_context = await self._enrich_context(message, memory_context)
        prompt = self.build_prompt(
            message=message,
            history=history,
            memory_context=enriched_context,
            response_style=response_style,
        )
        async for chunk in self.llm.stream(
            prompt=prompt,
            system_prompt=self.system_prompt,
        ):
            yield chunk
