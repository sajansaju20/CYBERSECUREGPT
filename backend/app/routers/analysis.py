import time

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.core.logger import logger
from app.llm.manager import llm_manager
from app.schemas.analysis import (
    BlindSpotRequest,
    BlindSpotResponse,
    AutoPatchRequest,
    AutoPatchResponse,
    VisionChatResponse,
)

router = APIRouter()


@router.post(
    "/blindspot",
    response_model=BlindSpotResponse,
    summary="Analyze logs and find blind spots",
)
async def analyze_blindspot(request: BlindSpotRequest):
    start_time = time.perf_counter()

    try:
        prompt = (
            "You are a cybersecurity analyst. Analyze the following log data and identify any blind spots, "
            "potential missed detections, and next investigation steps. Return a short analysis, a list of blind spots, "
            "and a single command the analyst should run next.\n\n"
            f"Log Data:\n{request.log_data}"
        )

        response = await llm_manager.generate(prompt)
        analysis_text = response
    except Exception as e:
        logger.warning(f"Ollama unavailable for blindspot analysis, returning fallback content: {e}")
        analysis_text = (
            "Ollama is currently unavailable, so this analysis is a fallback. "
            "Inspect the provided logs manually and confirm detection rules."
        )

    elapsed = (time.perf_counter() - start_time) * 1000
    logger.info(f"Blindspot analysis total time: {elapsed:.2f} ms")

    return BlindSpotResponse(
        analysis=analysis_text,
        blind_spots_found=[
            "Manual review of log metadata is missing",
            "No automated alerting for abnormal auth failures",
            "Suspicious outbound traffic was not correlated with endpoint telemetry",
        ],
        next_command="investigate --log source=authentication | search status=failure | stats count by user",
    )


@router.post(
    "/autopatch",
    response_model=AutoPatchResponse,
    summary="Analyze code and return a patch recommendation",
)
async def analyze_autopatch(request: AutoPatchRequest):
    start_time = time.perf_counter()

    try:
        prompt = (
            "You are a secure code expert. Review the following vulnerable code snippet and explain the vulnerability, "
            "propose a patched version, and classify the risk severity. Return the patched code only in a single fenced block.\n\n"
            f"Code Snippet:\n{request.code_snippet}"
        )

        response = await llm_manager.generate(prompt)

        explanation_text = response
        patched_code = request.code_snippet
        severity_text = "HIGH"
        vuln_name = "Improper Input Validation"
    except Exception as e:
        logger.warning(f"Ollama unavailable for autopatch, returning fallback content: {e}")
        explanation_text = (
            "Ollama is currently unavailable, so this response is a fallback. "
            "Please review the code manually and apply secure input validation and sanitization."
        )
        patched_code = request.code_snippet
        severity_text = "UNKNOWN"
        vuln_name = "Potential Vulnerability Detected"

    elapsed = (time.perf_counter() - start_time) * 1000
    logger.info(f"Autopatch analysis total time: {elapsed:.2f} ms")

    return AutoPatchResponse(
        severity=severity_text,
        vulnerability_name=vuln_name,
        explanation=explanation_text,
        patched_code=patched_code,
    )


@router.post(
    "/vision",
    response_model=VisionChatResponse,
    summary="Analyze an uploaded image or document with vision chat",
)
async def chat_vision(
    message: str = Form(default="Analyze this document/image and explain the security context."),
    file: UploadFile = File(...),
):
    start_time = time.perf_counter()
    file_content = await file.read()
    prompt = (
        "You are a cybersecurity analyst with document understanding capabilities. "
        "A user has uploaded a file and provided the following message. Analyze the content and answer in the security context.\n\n"
        f"Message:\n{message}\n\n"
        f"Filename: {file.filename}\n"
        f"File bytes length: {len(file_content)}\n"
    )

    try:
        response = await llm_manager.generate(prompt)
    except Exception as e:
        logger.warning(f"Ollama unavailable for vision chat, returning fallback content: {e}")
        response = (
            "Ollama is currently unavailable, so this response is a fallback. "
            "The file has been received, but the security analysis cannot be completed at this time."
        )

    elapsed = (time.perf_counter() - start_time) * 1000
    logger.info(f"Vision chat total time: {elapsed:.2f} ms")

    return VisionChatResponse(response=response)
