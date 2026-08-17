"""
Base Tool Interface
"""

from abc import ABC, abstractmethod

from app.tools.models import ToolResult


class BaseTool(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique tool name."""
        pass

    @property
    def description(self) -> str:
        """Tool description."""
        return ""

    @abstractmethod
    async def execute(self, query: str) -> ToolResult:
        """
        Execute the tool.
        """
        pass