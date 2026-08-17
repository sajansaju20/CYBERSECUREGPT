from app.tools.registry import ToolRegistry
from app.tools.ioc_tool import IOCTool

registry = ToolRegistry()

# Register all tools
registry.register(IOCTool())