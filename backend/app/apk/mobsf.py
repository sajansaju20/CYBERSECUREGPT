"""
CyberSecureGPT MobSF (Mobile Security Framework) Integration
"""

from typing import Any, Dict
import httpx

from app.apk.base import BaseAPKAnalyzer
from app.apk.models import APKAnalysisReport
from app.core.config import settings
from app.core.logger import logger


class MobSFClient(BaseAPKAnalyzer):
    """Asynchronous REST Client for Mobile Security Framework (MobSF)."""

    @property
    def name(self) -> str:
        return "mobsf"

    @property
    def is_configured(self) -> bool:
        return bool(settings.MOBSF_URL and settings.MOBSF_API_KEY)

    async def analyze(self, file_path: str, file_name: str) -> APKAnalysisReport:
        if not self.is_configured:
            logger.info("[APK] MobSF is not configured.")
            return APKAnalysisReport(
                file_name=file_name,
                file_size_bytes=0,
                sha256="",
                status="failed",
                error_message="MobSF is not configured or reachable.",
            )

        headers = {"Authorization": settings.MOBSF_API_KEY}
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # 1. Upload APK to MobSF
                with open(file_path, "rb") as f:
                    files = {"file": (file_name, f, "application/vnd.android.package-archive")}
                    upload_res = await client.post(
                        f"{settings.MOBSF_URL.rstrip('/')}/api/v1/upload",
                        files=files,
                        headers=headers,
                    )

                if upload_res.status_code != 200:
                    return APKAnalysisReport(
                        file_name=file_name,
                        file_size_bytes=0,
                        sha256="",
                        status="failed",
                        error_message=f"MobSF upload failed: HTTP {upload_res.status_code}",
                    )

                upload_data = upload_res.json()
                scan_hash = upload_data.get("hash")

                # 2. Trigger Scan
                scan_res = await client.post(
                    f"{settings.MOBSF_URL.rstrip('/')}/api/v1/scan",
                    data={"hash": scan_hash},
                    headers=headers,
                )

                if scan_res.status_code == 200:
                    scan_data = scan_res.json()
                    permissions = list(scan_data.get("permissions", {}).keys())
                    dangerous = [p for p, v in scan_data.get("permissions", {}).items() if v.get("status") == "dangerous"]

                    return APKAnalysisReport(
                        file_name=file_name,
                        file_size_bytes=scan_data.get("size", 0),
                        sha256=scan_hash or "",
                        package_name=scan_data.get("package_name", "Unknown"),
                        version_name=scan_data.get("version_name"),
                        version_code=str(scan_data.get("version_code", "")),
                        permissions=permissions,
                        dangerous_permissions=dangerous,
                        activities=scan_data.get("activities", []),
                        services=scan_data.get("services", []),
                        receivers=scan_data.get("receivers", []),
                        providers=scan_data.get("providers", []),
                        exported_components=scan_data.get("exported_activities", []) + scan_data.get("exported_services", []),
                        network_endpoints=scan_data.get("urls", []),
                        risk_score=int(scan_data.get("security_score", 50)),
                        risk_verdict="HIGH" if len(dangerous) > 3 else "MEDIUM",
                        tools_used=["mobsf"],
                        status="completed",
                    )
                else:
                    return APKAnalysisReport(
                        file_name=file_name,
                        file_size_bytes=0,
                        sha256=scan_hash or "",
                        status="partial",
                        error_message=f"MobSF scan returned HTTP {scan_res.status_code}",
                    )

        except Exception as exc:
            logger.warning(f"[APK] MobSF analysis failed: {exc}")
            return APKAnalysisReport(
                file_name=file_name,
                file_size_bytes=0,
                sha256="",
                status="failed",
                error_message=f"MobSF error: {str(exc)}",
            )

    async def health(self) -> Dict[str, Any]:
        return {
            "tool": "mobsf",
            "status": "online" if self.is_configured else "not_configured",
            "configured": self.is_configured,
        }


# Global MobSF client instance
mobsf_client = MobSFClient()
