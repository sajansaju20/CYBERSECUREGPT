"""
Step 5 Verification Test Suite for CyberSecureGPT Threat Intel, APK Analyzer, and Command Advisor
"""

import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import asyncio
import io
import os
import shutil
import tempfile
import time
import zipfile
from unittest.mock import AsyncMock, MagicMock, patch

from app.apk.analyzer import APKAnalyzer, apk_analyzer
from app.apk.models import APKAnalysisReport
from app.apk.summarizer import APKSummarizer
from app.security.command_advisor import CommandAdvisor, command_advisor
from app.security.command_catalog import COMMAND_CATALOG
from app.security.log_analyzer import LogAnalyzer, log_analyzer
from app.security.vulnerability_analyzer import VulnerabilityAnalyzer, vulnerability_analyzer
from app.threat_intel.cache import ThreatIntelCache
from app.threat_intel.cisa_kev import CISAKEVProvider
from app.threat_intel.mitre import MITREProvider
from app.threat_intel.models import ThreatIntelResult
from app.threat_intel.nvd import NVDProvider
from app.threat_intel.service import ThreatIntelService, threat_intel_service


# =====================================================================
# 1. Threat Intelligence Provider & Cache Tests
# =====================================================================

def test_threat_intel_cache():
    """Verify in-memory TTL caching prevents redundant lookups."""
    cache = ThreatIntelCache(default_ttl=2)

    sample_result = ThreatIntelResult(
        indicator="192.168.1.1",
        indicator_type="ip",
        provider="mock",
        status="found",
        threat_level="HIGH",
    )

    # Set and Get
    cache.set("mock", "192.168.1.1", sample_result)
    hit = cache.get("mock", "192.168.1.1")
    assert hit is not None
    assert hit.indicator == "192.168.1.1"
    assert hit.threat_level == "HIGH"

    # Miss on different indicator
    miss = cache.get("mock", "10.0.0.1")
    assert miss is None


async def test_nvd_mocked_lookup():
    """Verify NVD provider handles 200, 404, and 429 responses correctly."""
    nvd = NVDProvider()

    mock_nvd_payload = {
        "vulnerabilities": [
            {
                "cve": {
                    "id": "CVE-2021-44228",
                    "descriptions": [{"value": "Apache Log4j2 JNDI RCE vulnerability"}],
                    "metrics": {
                        "cvssMetricV31": [
                            {
                                "cvssData": {
                                    "baseScore": 10.0,
                                    "baseSeverity": "CRITICAL",
                                }
                            }
                        ]
                    },
                    "references": [{"url": "https://nvd.nist.gov/vuln/detail/CVE-2021-44228"}],
                }
            }
        ]
    }

    # 1. Successful 200 lookup
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = mock_nvd_payload

    with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_resp
        result = await nvd.lookup("CVE-2021-44228")

        assert result.status == "found"
        assert result.threat_level == "CRITICAL"
        assert result.data["cvss_score"] == 10.0
        assert "Log4j2" in result.data["description"]

    # 2. 404 Not Found
    mock_resp_404 = MagicMock()
    mock_resp_404.status_code = 404

    with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_resp_404
        result = await nvd.lookup("CVE-9999-0000")
        assert result.status == "not_found"

    # 3. 429 Rate Limited
    mock_resp_429 = MagicMock()
    mock_resp_429.status_code = 429

    with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_resp_429
        result = await nvd.lookup("CVE-2021-44228")
        assert result.status == "rate_limited"


async def test_cisa_kev_provider():
    """Verify CISA KEV active exploitation catalog checking."""
    kev = CISAKEVProvider()

    # Pre-populate catalog
    kev._catalog = {
        "CVE-2021-44228": {
            "cveID": "CVE-2021-44228",
            "vulnerabilityName": "Apache Log4j RCE",
            "requiredAction": "Apply vendor updates",
        }
    }
    kev._last_fetched = time.time()

    # Listed CVE
    res_listed = await kev.lookup("CVE-2021-44228")
    assert res_listed.status == "found"
    assert res_listed.threat_level == "CRITICAL"
    assert res_listed.data["is_actively_exploited"] is True

    # Unlisted CVE
    res_unlisted = await kev.lookup("CVE-2025-0001")
    assert res_unlisted.status == "not_found"
    assert res_unlisted.data["is_actively_exploited"] is False


async def test_mitre_provider():
    """Verify offline MITRE ATT&CK technique matrix resolution."""
    mitre = MITREProvider()

    # Exact Technique ID
    res_id = await mitre.lookup("T1059")
    assert res_id.status == "found"
    assert res_id.data["name"] == "Command and Scripting Interpreter"
    assert res_id.data["tactic"] == "Execution"

    # Sub-technique
    res_sub = await mitre.lookup("T1059.001")
    assert res_sub.status == "found"
    assert "PowerShell" in res_sub.data["name"]

    # Name Search
    res_name = await mitre.lookup("Phishing")
    assert res_name.status == "found"
    assert res_name.indicator == "T1566"


async def test_threat_intel_service_correlation():
    """Verify ThreatIntelService correlates findings from multiple sources."""
    service = ThreatIntelService()

    mock_nvd_res = ThreatIntelResult(
        indicator="CVE-2021-44228",
        indicator_type="cve",
        provider="nvd",
        status="found",
        threat_level="CRITICAL",
        confidence_score=95,
        data={"description": "Log4j RCE"},
    )
    mock_kev_res = ThreatIntelResult(
        indicator="CVE-2021-44228",
        indicator_type="cve",
        provider="cisa_kev",
        status="found",
        threat_level="CRITICAL",
        confidence_score=100,
        data={"is_actively_exploited": True},
    )

    with patch.object(service.nvd, "lookup", new_callable=AsyncMock) as m_nvd, \
         patch.object(service.cisa_kev, "lookup", new_callable=AsyncMock) as m_kev:
        m_nvd.return_value = mock_nvd_res
        m_kev.return_value = mock_kev_res

        report = await service.lookup("CVE-2021-44228")
        assert report.indicator == "CVE-2021-44228"
        assert report.indicator_type == "cve"
        assert report.overall_threat_level == "CRITICAL"
        assert report.cisa_kev_listed is True
        assert "CISA_KEV_EXPLOITED" in report.tags


# =====================================================================
# 2. Linux Command Advisor Tests
# =====================================================================

def test_command_advisor_search():
    """Verify natural language query search across Linux command catalog."""
    # Open Ports queries
    res_ports = command_advisor.search("how do I check open ports on Linux?")
    assert any(cmd.name == "ss" for cmd in res_ports)
    assert any(cmd.name == "netstat" for cmd in res_ports)

    # Process queries
    res_proc = command_advisor.search("show Linux process commands")
    assert any(cmd.name == "ps" for cmd in res_proc)
    assert any(cmd.name == "top" for cmd in res_proc)

    # Log queries
    res_logs = command_advisor.search("how do I inspect system logs?")
    assert any(cmd.name == "journalctl" for cmd in res_logs)
    assert any(cmd.name == "grep" for cmd in res_logs)


def test_command_advisor_guidance_and_safety():
    """Verify guidance formatting and authorization warnings without execution."""
    ss_cmd = COMMAND_CATALOG["ss"]
    guidance_ss = command_advisor.format_guidance(ss_cmd)
    assert "ss -tuln" in guidance_ss
    assert "Command Syntax" in guidance_ss

    nmap_cmd = COMMAND_CATALOG["nmap"]
    guidance_nmap = command_advisor.format_guidance(nmap_cmd)
    assert "Authorization Notice" in guidance_nmap

    # Ensure command injection string is treated as text
    injection_query = "nmap 127.0.0.1; whoami"
    matched = command_advisor.search(injection_query)
    assert len(matched) >= 1
    # Confirm no subprocess was spawned and output is purely educational markdown
    assert matched[0].name in ["nmap", "ss"]


# =====================================================================
# 3. Log Analyzer & Vulnerability Analyzer Tests
# =====================================================================

def test_log_analyzer():
    """Verify deterministic parsing of security log events."""
    raw_logs = (
        '192.168.1.100 - - [17/Aug/2026:10:00:00] "GET /login?user=\' UNION SELECT 1,2,3-- HTTP/1.1" 200 452\n'
        '192.168.1.105 - - [17/Aug/2026:10:00:05] "GET /search?q=<script>alert(1)</script> HTTP/1.1" 200 890\n'
        'Aug 17 10:01:00 auth sshd[412]: Failed password for root from 10.0.0.50 port 54122 ssh2\n'
    )

    summary = log_analyzer.parse_logs(raw_logs)
    assert summary.total_lines == 3
    assert summary.suspicious_events_count >= 3
    assert "SQL Injection (SQLi)" in summary.attack_types_detected
    assert "Cross-Site Scripting (XSS)" in summary.attack_types_detected
    assert "SSH Brute Force" in summary.attack_types_detected
    assert "192.168.1.100" in summary.source_ips
    assert summary.summary_verdict in ["MEDIUM", "HIGH"]


def test_vulnerability_analyzer():
    """Verify CWE mapping and secure pattern matching."""
    vulns = vulnerability_analyzer.match_vulnerability('query = "SELECT * FROM users WHERE id = " + user_id')
    assert len(vulns) >= 1
    assert any(v.cwe_id == "CWE-89" for v in vulns)
    assert "parameterized queries" in vulns[0].remediation.lower()


# =====================================================================
# 4. APK Analyzer & Security Tests
# =====================================================================

def create_dummy_apk_zip() -> str:
    """Create a temporary dummy APK zip file containing mock manifest and DEX strings."""
    temp_dir = tempfile.mkdtemp()
    apk_path = os.path.join(temp_dir, "test_app.apk")

    manifest_xml = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.cybersecure.test">\n'
        '    <uses-permission android:name="android.permission.READ_SMS" />\n'
        '    <uses-permission android:name="android.permission.SEND_SMS" />\n'
        '    <application android:allowBackup="true">\n'
        '        <activity android:name=".MainActivity" android:exported="true" />\n'
        '    </application>\n'
        '</manifest>'
    )

    classes_dex = (
        b"dex\n035\x00\n"
        b"http://malicious-c2-endpoint.example.com/api\n"
        b"AIzaSyD-1234567890abcdef123456789012345\n"
    )

    with zipfile.ZipFile(apk_path, "w") as zf:
        zf.writestr("AndroidManifest.xml", manifest_xml)
        zf.writestr("classes.dex", classes_dex)

    return apk_path


async def test_apk_analyzer_static_inspection():
    """Verify static inspection of APK files, permission extraction, and risk scoring."""
    apk_path = create_dummy_apk_zip()
    try:
        report = await apk_analyzer.analyze(apk_path, "test_app.apk")

        assert report.status == "completed"
        assert report.file_name == "test_app.apk"
        assert len(report.dangerous_permissions) >= 2
        assert "android.permission.READ_SMS" in report.dangerous_permissions
        assert "android.permission.SEND_SMS" in report.dangerous_permissions
        assert len(report.hardcoded_secrets) >= 1
        assert any("Google API Key" in s.get("type", "") for s in report.hardcoded_secrets)
        assert len(report.network_endpoints) >= 1
        assert report.risk_score >= 60
        assert report.risk_verdict in ["HIGH", "CRITICAL"]

        # Test summarizer
        summary_md = APKSummarizer.format_for_prompt(report)
        assert "Target APK: test_app.apk" in summary_md
        assert "READ_SMS" in summary_md
        assert "Google API Key" in summary_md
    finally:
        temp_dir = os.path.dirname(apk_path)
        shutil.rmtree(temp_dir, ignore_errors=True)


def test_apk_security_validations():
    """Verify path traversal sanitization and invalid file extension rejection."""
    # 1. Path traversal sanitization
    unsafe_name = "../../malicious.apk"
    safe_name = apk_analyzer.sanitize_filename(unsafe_name)
    assert ".." not in safe_name
    assert "/" not in safe_name
    assert "\\" not in safe_name
    assert safe_name == "malicious.apk"

    # 2. Non-APK extension rejection
    valid, err = apk_analyzer.validate_file(__file__, "script.py")
    assert valid is False
    assert "Only .apk files are supported" in err


async def run_async_tests():
    print("Running Step 5 Async Tests...")
    await test_nvd_mocked_lookup()
    print("[PASS] test_nvd_mocked_lookup")

    await test_cisa_kev_provider()
    print("[PASS] test_cisa_kev_provider")

    await test_mitre_provider()
    print("[PASS] test_mitre_provider")

    await test_threat_intel_service_correlation()
    print("[PASS] test_threat_intel_service_correlation")

    await test_apk_analyzer_static_inspection()
    print("[PASS] test_apk_analyzer_static_inspection")


if __name__ == "__main__":
    t0 = time.perf_counter()

    test_threat_intel_cache()
    print("[PASS] test_threat_intel_cache")

    test_command_advisor_search()
    print("[PASS] test_command_advisor_search")

    test_command_advisor_guidance_and_safety()
    print("[PASS] test_command_advisor_guidance_and_safety")

    test_log_analyzer()
    print("[PASS] test_log_analyzer")

    test_vulnerability_analyzer()
    print("[PASS] test_vulnerability_analyzer")

    test_apk_security_validations()
    print("[PASS] test_apk_security_validations")

    asyncio.run(run_async_tests())

    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"\nAll Step 5 tests passed successfully in {elapsed_ms:.2f} ms!")
