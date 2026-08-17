"""
CyberSecureGPT Threat Intelligence Normalizer
Normalizes disparate third-party provider responses into a unified ThreatIntelResult.
"""

from typing import Any, Dict, List, Optional
from app.threat_intel.models import ThreatIntelResult


class ThreatIntelNormalizer:
    """Normalizes raw provider payloads into consistent ThreatIntelResult objects."""

    @staticmethod
    def normalize_nvd(cve_id: str, raw_data: Dict[str, Any]) -> ThreatIntelResult:
        """Normalize NIST NVD response."""
        vulnerabilities = raw_data.get("vulnerabilities", [])
        if not vulnerabilities:
            return ThreatIntelResult(
                indicator=cve_id,
                indicator_type="cve",
                provider="nvd",
                status="not_found",
                threat_level="UNKNOWN",
                source="NIST NVD",
            )

        cve_item = vulnerabilities[0].get("cve", {})
        descriptions = cve_item.get("descriptions", [])
        desc = descriptions[0].get("value", "No description provided.") if descriptions else "No description"

        metrics = cve_item.get("metrics", {})
        cvss_score = None
        severity = "MEDIUM"

        # Check CVSS v3.1 or v3.0 or v2.0
        if "cvssMetricV31" in metrics:
            cvss_data = metrics["cvssMetricV31"][0].get("cvssData", {})
            cvss_score = cvss_data.get("baseScore")
            severity = cvss_data.get("baseSeverity", "MEDIUM").upper()
        elif "cvssMetricV30" in metrics:
            cvss_data = metrics["cvssMetricV30"][0].get("cvssData", {})
            cvss_score = cvss_data.get("baseScore")
            severity = cvss_data.get("baseSeverity", "MEDIUM").upper()

        references = [r.get("url", "") for r in cve_item.get("references", []) if r.get("url")]

        return ThreatIntelResult(
            indicator=cve_id,
            indicator_type="cve",
            provider="nvd",
            status="found",
            threat_level=severity,
            confidence_score=95,
            data={
                "description": desc,
                "cvss_score": cvss_score,
                "severity": severity,
                "published_date": cve_item.get("published"),
                "last_modified": cve_item.get("lastModified"),
            },
            references=references[:5],
            source="NIST National Vulnerability Database (NVD)",
        )

    @staticmethod
    def normalize_cisa_kev(cve_id: str, is_listed: bool, details: Optional[Dict[str, Any]] = None) -> ThreatIntelResult:
        """Normalize CISA KEV response."""
        if not is_listed or not details:
            return ThreatIntelResult(
                indicator=cve_id,
                indicator_type="cve",
                provider="cisa_kev",
                status="not_found",
                threat_level="LOW",
                confidence_score=90,
                data={"is_actively_exploited": False},
                source="CISA Known Exploited Vulnerabilities Catalog",
            )

        return ThreatIntelResult(
            indicator=cve_id,
            indicator_type="cve",
            provider="cisa_kev",
            status="found",
            threat_level="CRITICAL",
            confidence_score=100,
            data={
                "is_actively_exploited": True,
                "vulnerability_name": details.get("vulnerabilityName", ""),
                "action_required": details.get("requiredAction", ""),
                "due_date": details.get("dueDate", ""),
                "date_added": details.get("dateAdded", ""),
            },
            references=[details.get("notes", "https://www.cisa.gov/known-exploited-vulnerabilities-catalog")],
            source="CISA Known Exploited Vulnerabilities (KEV)",
        )

    @staticmethod
    def normalize_abuseipdb(ip: str, raw_data: Dict[str, Any]) -> ThreatIntelResult:
        """Normalize AbuseIPDB IP reputation."""
        data = raw_data.get("data", {})
        score = data.get("abuseConfidenceScore", 0)

        if score >= 75:
            threat_level = "CRITICAL"
        elif score >= 50:
            threat_level = "HIGH"
        elif score >= 25:
            threat_level = "MEDIUM"
        else:
            threat_level = "LOW"

        return ThreatIntelResult(
            indicator=ip,
            indicator_type="ip",
            provider="abuseipdb",
            status="found",
            threat_level=threat_level,
            confidence_score=score,
            data={
                "abuse_confidence_score": score,
                "country_code": data.get("countryCode"),
                "isp": data.get("isp"),
                "domain": data.get("domain"),
                "total_reports": data.get("totalReports", 0),
                "is_whitelisted": data.get("isWhitelisted", False),
            },
            source="AbuseIPDB IP Reputation",
        )

    @staticmethod
    def normalize_virustotal(indicator: str, indicator_type: str, raw_data: Dict[str, Any]) -> ThreatIntelResult:
        """Normalize VirusTotal v3 response."""
        attributes = raw_data.get("data", {}).get("attributes", {})
        stats = attributes.get("last_analysis_stats", {})
        malicious = stats.get("malicious", 0)
        suspicious = stats.get("suspicious", 0)
        harmless = stats.get("harmless", 0)
        undetected = stats.get("undetected", 0)

        total = malicious + suspicious + harmless + undetected

        if malicious >= 5:
            threat_level = "CRITICAL"
            confidence = min(95, malicious * 10)
        elif malicious >= 1:
            threat_level = "HIGH"
            confidence = 75
        elif suspicious >= 2:
            threat_level = "MEDIUM"
            confidence = 50
        else:
            threat_level = "LOW"
            confidence = 20

        return ThreatIntelResult(
            indicator=indicator,
            indicator_type=indicator_type,
            provider="virustotal",
            status="found",
            threat_level=threat_level,
            confidence_score=confidence,
            data={
                "malicious_count": malicious,
                "suspicious_count": suspicious,
                "harmless_count": harmless,
                "total_engines": total,
                "reputation": attributes.get("reputation", 0),
                "popular_threat_classification": attributes.get("popular_threat_classification", {}),
            },
            references=[f"https://www.virustotal.com/gui/search/{indicator}"],
            source="VirusTotal Threat Engine",
        )
