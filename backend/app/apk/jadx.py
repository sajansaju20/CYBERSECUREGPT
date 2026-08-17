"""
CyberSecureGPT JADX Decompiler Integration
Provides controlled, secure subprocess execution for static bytecode analysis.
"""

import asyncio
import os
import shutil
import tempfile
from typing import Any, Dict
from pathlib import Path

from app.apk.base import BaseAPKAnalyzer
from app.apk.models import APKAnalysisReport
from app.core.config import settings
from app.core.logger import logger


class JADXDecompiler(BaseAPKAnalyzer):
    """Secure subprocess wrapper for JADX command-line decompiler."""

    @property
    def name(self) -> str:
        return "jadx"

    def is_available(self) -> bool:
        jadx_bin = settings.JADX_PATH or shutil.which("jadx")
        return bool(jadx_bin and (os.path.exists(jadx_bin) or shutil.which(jadx_bin)))

    async def analyze(self, file_path: str, file_name: str) -> APKAnalysisReport:
        jadx_bin = settings.JADX_PATH or shutil.which("jadx")

        if not jadx_bin or not (os.path.exists(jadx_bin) or shutil.which(jadx_bin)):
            logger.info("[APK] JADX is not installed or configured.")
            return APKAnalysisReport(
                file_name=file_name,
                file_size_bytes=0,
                sha256="",
                status="failed",
                error_message="JADX is not configured or installed on the system.",
            )

        # Ensure safe temporary destination
        temp_out = tempfile.mkdtemp(prefix="jadx_out_")

        try:
            # Controlled argument list - NEVER use shell=True
            args = [
                jadx_bin,
                "-d", temp_out,
                "--no-res",  # Faster decompilation
                file_path,
            ]

            logger.info(f"[JADX] Executing controlled decompilation on {file_name}")

            proc = await asyncio.create_subprocess_exec(
                *args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            try:
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30.0)
            except asyncio.TimeoutError:
                proc.kill()
                logger.warning(f"[JADX] Decompilation timed out for {file_name}")
                return APKAnalysisReport(
                    file_name=file_name,
                    file_size_bytes=0,
                    sha256="",
                    status="failed",
                    error_message="JADX decompilation timed out.",
                )

            # Analyze extracted sources for hardcoded strings/secrets
            hardcoded_secrets = []
            found_urls = []

            for root, _, files in os.walk(temp_out):
                for f in files:
                    if f.endswith(".java"):
                        full_f = os.path.join(root, f)
                        try:
                            with open(full_f, "r", encoding="utf-8", errors="ignore") as jf:
                                content = jf.read()
                                if "api_key" in content.lower() or "secret" in content.lower():
                                    hardcoded_secrets.append({"source": f, "indicator": "Potential API Key / Secret Reference"})
                                if "http://" in content or "https://" in content:
                                    found_urls.append(f)
                        except Exception:
                            continue

            return APKAnalysisReport(
                file_name=file_name,
                file_size_bytes=os.path.getsize(file_path) if os.path.exists(file_path) else 0,
                sha256="",
                hardcoded_secrets=hardcoded_secrets[:10],
                network_endpoints=list(set(found_urls))[:10],
                tools_used=["jadx"],
                status="completed",
            )

        except Exception as exc:
            logger.warning(f"[JADX] Execution error: {exc}")
            return APKAnalysisReport(
                file_name=file_name,
                file_size_bytes=0,
                sha256="",
                status="failed",
                error_message=str(exc),
            )
        finally:
            # Always clean up temporary directory
            shutil.rmtree(temp_out, ignore_errors=True)

    async def health(self) -> Dict[str, Any]:
        available = self.is_available()
        jadx_bin = settings.JADX_PATH or shutil.which("jadx")
        return {
            "tool": "jadx",
            "status": "online" if available else "not_configured",
            "path": jadx_bin if available else None,
        }


# Global JADX decompiler instance
jadx_runner = JADXDecompiler()
