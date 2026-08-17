"""
CyberSecureGPT Base Threat Intelligence Provider Interface
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List
from app.threat_intel.models import ThreatIntelResult


class BaseThreatIntelProvider(ABC):
    """
    Abstract Base Class for all Threat Intelligence Feeds and API Connectors.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name (e.g. 'nvd', 'cisa_kev', 'virustotal')."""
        pass

    @property
    @abstractmethod
    def supported_types(self) -> List[str]:
        """List of supported IOC types (e.g. ['cve'], ['ip', 'domain', 'hash'])."""
        pass

    @abstractmethod
    async def lookup(self, indicator: str, indicator_type: str) -> ThreatIntelResult:
        """Query the provider and return a normalized ThreatIntelResult."""
        pass

    @abstractmethod
    async def health(self) -> Dict[str, Any]:
        """Check provider reachability and configuration status."""
        pass
