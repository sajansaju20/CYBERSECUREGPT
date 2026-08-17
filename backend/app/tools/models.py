from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass
class ToolResult:
    success: bool
    tool: str
    data: Any = None
    message: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)