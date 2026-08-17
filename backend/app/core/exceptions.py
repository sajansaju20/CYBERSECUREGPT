"""
CyberSecureGPT Core Domain Exceptions and Global Handlers
"""

from typing import Any, Optional
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.core.logger import logger


class CyberSecureGPTException(Exception):
    """Base exception for all CyberSecureGPT errors."""

    def __init__(
        self,
        message: str = "An unexpected error occurred in CyberSecureGPT.",
        code: str = "INTERNAL_ERROR",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[Any] = None,
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details


class LLMUnavailableException(CyberSecureGPTException):
    """Raised when local Ollama or LLM service is offline, model is missing, or inference fails."""

    def __init__(
        self,
        message: str = "Local AI model is currently unavailable.",
        code: str = "LLM_UNAVAILABLE",
        status_code: int = status.HTTP_503_SERVICE_UNAVAILABLE,
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status_code,
            details=details,
        )


class OllamaUnavailableException(LLMUnavailableException):
    """Raised when Ollama daemon is not running or host connection is refused."""

    def __init__(
        self,
        message: str = "Local AI model is currently unavailable.",
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code="LLM_UNAVAILABLE",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details,
        )


class ModelNotFoundException(LLMUnavailableException):
    """Raised when the requested Ollama model is not installed."""

    def __init__(
        self,
        message: str = "Configured LLM model is not installed in Ollama.",
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code="MODEL_NOT_FOUND",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details,
        )


class OllamaTimeoutException(LLMUnavailableException):
    """Raised when Ollama inference exceeds configured timeout."""

    def __init__(
        self,
        message: str = "The local AI model took too long to respond. Try a shorter challenge input or retry.",
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code="LLM_TIMEOUT",
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            details=details,
        )


class OllamaGenerationException(LLMUnavailableException):
    """Raised when generation fails during token streaming or model execution."""

    def __init__(
        self,
        message: str = "Local AI generation failed during processing.",
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code="LLM_GENERATION_FAILED",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details,
        )


class InvalidRequestException(CyberSecureGPTException):
    """Raised when a user request contains invalid or malicious payloads."""

    def __init__(self, message: str = "Invalid request payload.", details: Optional[Any] = None):
        super().__init__(
            message=message,
            code="INVALID_REQUEST",
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details,
        )


class ResourceNotFoundException(CyberSecureGPTException):
    """Raised when a conversation, IOC, or requested file is not found."""

    def __init__(self, message: str = "Requested resource not found.", details: Optional[Any] = None):
        super().__init__(
            message=message,
            code="NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND,
            details=details,
        )


class ToolExecutionException(CyberSecureGPTException):
    """Raised when an optional cybersecurity integration or tool fails."""

    def __init__(self, message: str = "Cybersecurity tool execution failed.", details: Optional[Any] = None):
        super().__init__(
            message=message,
            code="TOOL_EXECUTION_ERROR",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details,
        )


class RAGException(CyberSecureGPTException):
    """Raised when document retrieval or embedding fails."""

    def __init__(self, message: str = "RAG retrieval failed.", details: Optional[Any] = None):
        super().__init__(
            message=message,
            code="RAG_ERROR",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details,
        )


def register_exception_handlers(app: FastAPI):
    """Register domain, HTTP, validation, and global exception handlers on FastAPI instance."""

    @app.exception_handler(CyberSecureGPTException)
    async def cybersecuregpt_exception_handler(request: Request, exc: CyberSecureGPTException):
        logger.warning(f"[{exc.code}] {exc.message} - Path: {request.url.path}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": exc.message,
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                },
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        logger.warning(f"HTTP {exc.status_code} on {request.url.path}: {exc.detail}")
        error_code = f"HTTP_{exc.status_code}"
        if exc.status_code == 404:
            error_code = "NOT_FOUND"
        elif exc.status_code == 400:
            error_code = "BAD_REQUEST"
        elif exc.status_code == 413:
            error_code = "PAYLOAD_TOO_LARGE"
        elif exc.status_code == 429:
            error_code = "RATE_LIMIT_EXCEEDED"

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": str(exc.detail),
                "error": {
                    "code": error_code,
                    "message": str(exc.detail),
                },
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(f"Validation error on {request.url.path}: {exc.errors()}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "message": "Invalid request parameters.",
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid request schema.",
                    "details": exc.errors(),
                },
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception(f"Unhandled error on {request.url.path}: {exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "message": "CyberSecureGPT couldn't complete that request. Please try again.",
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "An unexpected error occurred during processing.",
                },
            },
        )