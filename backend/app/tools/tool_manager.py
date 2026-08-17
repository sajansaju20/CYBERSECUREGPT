from app.tools.registry import ToolRegistry
from app.tools.ioc_tool import IOCTool


registry = ToolRegistry()

registry.register(IOCTool())