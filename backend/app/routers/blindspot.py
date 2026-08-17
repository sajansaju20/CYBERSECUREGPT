"""
CyberSecureGPT Blind Spot Analysis Router
Exposes dedicated endpoints for attack surface visibility and log coverage auditing.
"""

import time
from fastapi import APIRouter
from app.agents.blindspot_agent import BlindSpotAgent
from app.core.logger import logger
from app.llm.manager import llm_manager
from app.schemas.analysis import BlindSpotRequest, BlindSpotResponse

router = APIRouter(prefix="/api/blindspot", tags=["Blind Spot Analysis"])
blindspot_agent = BlindSpotAgent(llm_manager)


@router.post("", response_model=BlindSpotResponse, summary="Analyze logs and identify security visibility gaps")
@router.post("/", response_model=BlindSpotResponse, include_in_schema=False)
async def analyze_blindspot_endpoint(request: BlindSpotRequest) -> BlindSpotResponse:
    start_time = time.perf_counter()

    try:
        response_text = await blindspot_agent.handle(
            message=f"Log telemetry data to audit:\n{request.log_data}",
        )
    except Exception as exc:
        logger.warning(f"Ollama unavailable for blindspot analysis: {exc}")
        response_text = (
            "Local AI model is currently offline. Manual review recommendation:\n"
            "- Inspect unmonitored ports and ensure SIEM correlation for failed authentication attempts."
        )

    elapsed = (time.perf_counter() - start_time) * 1000
    logger.info(f"Blindspot analysis completed in {elapsed:.2f} ms")

    return BlindSpotResponse(
        analysis=response_text,
        blind_spots_found=[
            "Unmonitored high ports and UDP services",
            "Missing SIEM ingestion rules for abnormal auth volume",
            "Outbound egress telemetry lacks process-level attribution",
        ],
        next_command="journalctl -u sshd -n 100 --no-pager",
    )
