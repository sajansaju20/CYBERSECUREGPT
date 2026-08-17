"""
CyberSecureGPT APK Findings Summarizer
Formats structured static analysis findings for LLM ingestion and reporting.
"""

from app.apk.models import APKAnalysisReport


class APKSummarizer:
    """Formats APK findings into Markdown context for prompt injection and reporting."""

    @staticmethod
    def format_for_prompt(report: APKAnalysisReport) -> str:
        """Format an APKAnalysisReport into a concise Markdown string for the LLM."""
        if report.status == "failed":
            return f"APK Analysis Failed for {report.file_name}: {report.error_message}"

        lines = [
            f"### Target APK: {report.file_name}",
            f"- **SHA-256**: `{report.sha256}`",
            f"- **File Size**: {report.file_size_bytes / (1024 * 1024):.2f} MB",
            f"- **Risk Verdict**: {report.risk_verdict} ({report.risk_score}/100)",
            "",
            "#### Risk Factors Identified:",
        ]

        if report.risk_factors:
            for factor in report.risk_factors:
                lines.append(f"- {factor}")
        else:
            lines.append("- No high-severity static risk factors identified.")

        lines.append("")
        lines.append(f"#### Dangerous Permissions ({len(report.dangerous_permissions)}):")
        if report.dangerous_permissions:
            for perm in report.dangerous_permissions[:8]:
                lines.append(f"- `{perm}`")
        else:
            lines.append("- None detected.")

        if report.hardcoded_secrets:
            lines.append("")
            lines.append(f"#### Hardcoded Secret Indicators ({len(report.hardcoded_secrets)}):")
            for sec in report.hardcoded_secrets[:5]:
                lines.append(f"- {sec.get('type')}: `{sec.get('match')}`")

        if report.network_endpoints:
            lines.append("")
            lines.append(f"#### Cleartext HTTP Network Endpoints ({len(report.network_endpoints)}):")
            for ep in report.network_endpoints[:5]:
                lines.append(f"- `{ep}`")

        return "\n".join(lines)
