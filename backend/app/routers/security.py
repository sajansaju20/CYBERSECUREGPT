"""
CyberSecureGPT Defensive Security Utilities Router
Endpoints for command catalog searching, defensive guidance, deterministic log triage, IOC extraction, and vulnerability mapping.
"""

from typing import Any, Dict, List
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.security.command_advisor import command_advisor
from app.security.command_catalog import COMMAND_CATALOG, CommandEntry
from app.security.log_analyzer import log_analyzer, LogAnalysisSummary
from app.security.ioc_extractor import SecurityIOCExtractor
from app.security.vulnerability_analyzer import vulnerability_analyzer, VulnerabilityAnalysisResult

router = APIRouter(prefix="/api/security", tags=["Security Tools"])


class CommandExplainRequest(BaseModel):
    query: str = Field(..., description="Natural language security query (e.g. 'how do I check open ports')")


class CommandExplainResponse(BaseModel):
    query: str
    matched_commands: List[CommandEntry]
    guidance: str


class LogParseRequest(BaseModel):
    log_data: str = Field(..., description="Raw server logs (auth.log, syslog, Nginx access)")


class IOCExtractRequest(BaseModel):
    text: str = Field(..., description="Unstructured security report, email, or alert text")


class VulnerabilityAnalyzeRequest(BaseModel):
    text: str = Field(..., description="Vulnerability description, CVE reference, or advisory text")


@router.get("/commands", response_model=List[CommandEntry], summary="List all cataloged defensive Linux commands")
async def list_commands() -> List[CommandEntry]:
    return list(COMMAND_CATALOG.values())


@router.post("/commands/explain", response_model=CommandExplainResponse, summary="Get structured defensive command advice")
async def explain_command(request: CommandExplainRequest) -> CommandExplainResponse:
    matched = command_advisor.search(request.query)
    guidance_blocks = [command_advisor.format_guidance(cmd) for cmd in matched]
    return CommandExplainResponse(
        query=request.query,
        matched_commands=matched,
        guidance="\n\n---\n\n".join(guidance_blocks),
    )


@router.post("/logs/parse", response_model=LogAnalysisSummary, summary="Deterministically parse and triage security logs")
@router.post("/logs/analyze", response_model=LogAnalysisSummary, summary="Deterministically analyze security logs")
async def parse_logs(request: LogParseRequest) -> LogAnalysisSummary:
    return log_analyzer.parse_logs(request.log_data)


@router.post("/ioc/extract", summary="Extract structured Indicators of Compromise from text")
async def extract_iocs(request: IOCExtractRequest) -> Dict[str, Any]:
    iocs = SecurityIOCExtractor.extract(request.text)
    return {
        "success": True,
        "ioc_count": len(iocs),
        "iocs": [ioc.model_dump() for ioc in iocs],
    }


@router.post("/vulnerability/analyze", response_model=VulnerabilityAnalysisResult, summary="Analyze text for mapped CWE vulnerabilities and mitigations")
async def analyze_vulnerability(request: VulnerabilityAnalyzeRequest) -> VulnerabilityAnalysisResult:
    return vulnerability_analyzer.analyze(request.text)
