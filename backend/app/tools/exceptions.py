class ToolError(Exception):
    """Base Tool Exception."""


class ToolExecutionError(ToolError):
    """Raised when tool execution fails."""


class ToolValidationError(ToolError):
    """Raised when tool input is invalid."""