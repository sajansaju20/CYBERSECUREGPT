"""
CyberSecureGPT APK Static Analysis Router
Endpoints for uploading, inspecting, and assessing Android package files.
"""

import os
import shutil
import tempfile
from typing import Any, Dict
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.apk.analyzer import apk_analyzer
from app.apk.models import APKAnalysisReport
from app.core.config import settings
from app.core.logger import logger

router = APIRouter(prefix="/api/apk", tags=["APK Analysis"])


@router.get("/health", summary="Check APK analysis engine status")
async def get_apk_health() -> Dict[str, Any]:
    return await apk_analyzer.health()


@router.post("/analyze", response_model=APKAnalysisReport, summary="Upload and statically analyze APK file")
async def analyze_apk(file: UploadFile = File(...)) -> APKAnalysisReport:
    raw_filename = file.filename or "upload.apk"
    safe_filename = apk_analyzer.sanitize_filename(raw_filename)

    if not safe_filename.lower().endswith(".apk"):
        raise HTTPException(
            status_code=400,
            detail="Invalid file extension. Only .apk files are supported.",
        )

    # Create temporary directory for safe inspection
    temp_dir = tempfile.mkdtemp(prefix="apk_upload_")
    temp_file_path = os.path.join(temp_dir, safe_filename)

    try:
        # Stream file to disk with size verification
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        bytes_written = 0

        with open(temp_file_path, "wb") as f:
            while chunk := await file.read(65536):
                bytes_written += len(chunk)
                if bytes_written > max_bytes:
                    raise HTTPException(
                        status_code=413,
                        detail=f"Uploaded file exceeds {settings.MAX_UPLOAD_SIZE_MB}MB size limit.",
                    )
                f.write(chunk)

        # Execute static analysis
        report = await apk_analyzer.analyze(temp_file_path, safe_filename)
        return report

    finally:
        # Cleanup temporary file and directory
        shutil.rmtree(temp_dir, ignore_errors=True)
