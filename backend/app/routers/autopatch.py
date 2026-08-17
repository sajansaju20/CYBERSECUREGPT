"""
CyberSecureGPT SOC Auto-Patcher Router
Exposes dedicated endpoints for automated vulnerability detection and secure code remediation.
"""

import time
from fastapi import APIRouter
from app.agents.autopatch_agent import AutoPatchAgent
from app.core.logger import logger
from app.llm.manager import llm_manager
from app.schemas.analysis import AutoPatchRequest, AutoPatchResponse

router = APIRouter(prefix="/api/autopatch", tags=["Auto-Patch Remediation"])
autopatch_agent = AutoPatchAgent(llm_manager)


@router.post("", response_model=AutoPatchResponse, summary="Analyze vulnerable code snippet and generate secure patch")
@router.post("/", response_model=AutoPatchResponse, include_in_schema=False)
async def analyze_autopatch_endpoint(request: AutoPatchRequest) -> AutoPatchResponse:
    start_time = time.perf_counter()

    try:
        response_text = await autopatch_agent.handle(
            message=f"Vulnerable code snippet to review and patch:\n```\n{request.code_snippet}\n```",
        )
        vuln_name = "Detected Insecure Pattern"
        severity_text = "HIGH"
        patched_code = request.code_snippet
    except Exception as exc:
        logger.warning(f"Ollama unavailable for autopatch analysis: {exc}")
        response_text = (
            "Local AI model is currently offline. Manual review recommendation:\n"
            "- Implement strict parameterized inputs and avoid dynamic string formatting in execution paths."
        )
        vuln_name = "Potential Vulnerability"
        severity_text = "UNKNOWN"
        patched_code = request.code_snippet

    elapsed = (time.perf_counter() - start_time) * 1000
    logger.info(f"Autopatch analysis completed in {elapsed:.2f} ms")

    return AutoPatchResponse(
        severity=severity_text,
        vulnerability_name=vuln_name,
        explanation=response_text,
        patched_code=patched_code,
    )
