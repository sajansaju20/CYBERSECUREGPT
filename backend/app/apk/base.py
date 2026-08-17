"""
CyberSecureGPT Base APK Analyzer Interface
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
from app.apk.models import APKAnalysisReport


class BaseAPKAnalyzer(ABC):
    """Abstract Base Class for APK Static Analyzers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Analyzer name (e.g. 'mobsf', 'jadx', 'heuristic')."""
        pass

    @abstractmethod
    async def analyze(self, file_path: str, file_name: str) -> APKAnalysisReport:
        """Perform static analysis on the target APK file path."""
        pass

    @abstractmethod
    async def health(self) -> Dict[str, Any]:
        """Check availability of the underlying analysis tool or service."""
        pass
