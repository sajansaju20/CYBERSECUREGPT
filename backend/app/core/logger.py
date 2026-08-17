"""
CyberSecureGPT Structured Logger
Provides clean, colored, secret-redacted console and file logging.
"""

import sys
import re
from loguru import logger

# Remove default logger configuration
logger.remove()

# Regex pattern to redact potential secrets from log lines
SECRET_PATTERNS = re.compile(
    r"(api[_-]?key|password|token|secret|authorization)\s*[:=]\s*['\"]?([A-Za-z0-9_\-\.]{8,})['\"]?",
    re.IGNORECASE,
)


def secret_filter(record):
    """Redact sensitive API keys, tokens, and passwords from logs."""
    message = record["message"]
    if SECRET_PATTERNS.search(message):
        record["message"] = SECRET_PATTERNS.sub(r"\1=***REDACTED***", message)
    return True


# Add structured console logger
logger.add(
    sys.stdout,
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    filter=secret_filter,
    colorize=True,
)

__all__ = ["logger"]