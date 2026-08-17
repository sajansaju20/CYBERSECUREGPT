"""
Step 7 Integration & Router Verification Test Suite for CyberSecureGPT
Validates all FastAPI routes, health probes, error handling, SSE streaming, and frontend API contracts.
"""

import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import io
import json
import time
import zipfile
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# =====================================================================
# 1. Root & Health Probes Tests
# =====================================================================

def test_root_endpoint():
    """Verify GET / returns application information and 200 OK."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "CyberSecureGPT" in data["data"]["application"]
    assert "running" in data["data"]["status"]
    assert "X-Request-ID" in response.headers
    assert "X-Process-Time" in response.headers


def test_basic_health_probe():
    """Verify GET /health returns simple health status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "CyberSecureGPT"


def test_detailed_system_health_matrix():
    """Verify GET /api/health returns detailed health matrix for all core & optional services."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded", "unhealthy"]
    services = data["services"]
    assert "fastapi" in services
    assert "chromadb" in services
    assert "embeddings" in services
    assert "nvd" in services
    assert "cisa_kev" in services
    assert "mitre" in services


def test_chat_health_probes():
    """Verify GET /api/chat/health and legacy /chat/health."""
    for path in ["/api/chat/health", "/chat/health"]:
        response = client.get(path)
        assert response.status_code == 200
        data = response.json()
        assert "provider" in data
        assert "model" in data


# =====================================================================
# 2. Chat Endpoints & SSE Streaming Tests
# =====================================================================

def test_chat_synchronous_endpoint():
    """Verify POST /api/chat and POST /chat return ChatResponse."""
    mock_resp = "Hello! I am CyberSecureGPT, your AI cybersecurity assistant."

    with patch("app.llm.manager.llm_manager.generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_resp

        for path in ["/api/chat", "/chat"]:
            payload = {
                "message": "hi",
                "conversation_id": "test_conv_step7",
            }
            response = client.post(path, json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["agent"] == "general"
            assert data["intent"].upper() == "GREETING"
            assert data["response"] == mock_resp


def test_chat_streaming_sse_endpoint():
    """Verify POST /api/chat/stream and POST /chat/stream return structured SSE stream."""
    mock_tokens = ["Cybersecurity", " is", " defense."]

    async def mock_stream_iter(*args, **kwargs):
        for t in mock_tokens:
            yield t

    with patch("app.llm.manager.llm_manager.stream", side_effect=mock_stream_iter):
        for path in ["/api/chat/stream", "/chat/stream"]:
            payload = {
                "message": "What is cybersecurity?",
                "conversation_id": "test_stream_conv_step7",
            }
            response = client.post(path, json=payload)
            assert response.status_code == 200
            assert "text/event-stream" in response.headers.get("content-type", "")

            # Parse lines from stream
            raw_text = response.text
            lines = [line.strip() for line in raw_text.split("\n") if line.startswith("data:")]

            # Verify SSE event formats
            assert len(lines) >= 3
            parsed_events = [json.loads(line.replace("data: ", "")) for line in lines]

            types = [e["type"] for e in parsed_events]
            assert "start" in types
            assert "cursor" in types
            assert "chunk" in types
            assert "done" in types

            # Verify final done event contains complete accumulated text
            done_event = next(e for e in parsed_events if e["type"] == "done")
            assert "Cybersecurity is defense." in done_event["text"]


# =====================================================================
# 3. Analysis & Specialized Endpoints (Blind Spot, AutoPatch, Vision)
# =====================================================================

def test_blindspot_endpoints():
    """Verify /analyze/blindspot, /chat/blindspot, and /api/blindspot."""
    mock_analysis = "Identified 3 unmonitored ports and absent SIEM ingestion."

    with patch("app.llm.manager.llm_manager.generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_analysis

        for path in ["/analyze/blindspot", "/chat/blindspot", "/api/blindspot"]:
            response = client.post(path, json={"log_data": "Failed password for root from 192.168.1.50"})
            assert response.status_code == 200
            data = response.json()
            assert "analysis" in data
            assert len(data["blind_spots_found"]) > 0
            assert "next_command" in data


def test_autopatch_endpoints():
    """Verify /analyze/autopatch, /chat/autopatch, and /api/autopatch."""
    mock_patch = "SELECT * FROM users WHERE id = %s"

    with patch("app.llm.manager.llm_manager.generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_patch

        for path in ["/analyze/autopatch", "/chat/autopatch", "/api/autopatch"]:
            response = client.post(path, json={"code_snippet": "cursor.execute('SELECT * FROM users WHERE id = ' + user_id)"})
            assert response.status_code == 200
            data = response.json()
            assert "severity" in data
            assert "vulnerability_name" in data
            assert "explanation" in data
            assert "patched_code" in data


def test_vision_endpoints():
    """Verify /chat/vision and /analyze/vision with multipart upload."""
    mock_vision_text = "Analysis of document: Detected TLS configuration review checklist."

    with patch("app.llm.manager.llm_manager.generate", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = mock_vision_text

        for path in ["/chat/vision", "/analyze/vision"]:
            file_content = b"TLS 1.3 Audit Checklist\n1. Disable 3DES\n2. Enforce Perfect Forward Secrecy"
            files = {"file": ("audit.txt", io.BytesIO(file_content), "text/plain")}
            data = {"message": "Audit this checklist"}

            response = client.post(path, data=data, files=files)
            assert response.status_code == 200
            res_data = response.json()
            assert "response" in res_data
            assert "TLS configuration" in res_data["response"]


# =====================================================================
# 4. Threat Intelligence Endpoints
# =====================================================================

def test_threat_intel_endpoints():
    """Verify /api/threat-intel/health, lookup, cve, ioc."""
    # Health
    res_health = client.get("/api/threat-intel/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "online"

    # CVE Lookup
    res_cve = client.post("/api/threat-intel/cve", json={"cve_id": "CVE-2021-44228"})
    assert res_cve.status_code == 200
    data_cve = res_cve.json()
    assert data_cve["indicator"] == "CVE-2021-44228"
    assert data_cve["indicator_type"] == "cve"

    # IOC Lookup
    res_ioc = client.post("/api/threat-intel/ioc", json={"ioc": "198.51.100.25", "ioc_type": "ip"})
    assert res_ioc.status_code == 200
    assert res_ioc.json()["indicator"] == "198.51.100.25"


# =====================================================================
# 5. APK Analysis Endpoints
# =====================================================================

def test_apk_endpoints():
    """Verify /api/apk/health and /api/apk/analyze."""
    # Health
    res_health = client.get("/api/apk/health")
    assert res_health.status_code == 200

    # Create dummy valid ZIP/APK in-memory
    apk_buf = io.BytesIO()
    with zipfile.ZipFile(apk_buf, "w") as z:
        z.writestr("AndroidManifest.xml", b"<?xml version='1.0'?><manifest package='com.test.app'></manifest>")
        z.writestr("classes.dex", b"DEX_DATA")
    apk_bytes = apk_buf.getvalue()

    files = {"file": ("test_security.apk", io.BytesIO(apk_bytes), "application/vnd.android.package-archive")}
    res_apk = client.post("/api/apk/analyze", files=files)
    assert res_apk.status_code == 200
    data = res_apk.json()
    assert data["file_name"] == "test_security.apk"
    assert "risk_score" in data
    assert "risk_verdict" in data


# =====================================================================
# 6. Security Tools & Command Advisor Endpoints
# =====================================================================

def test_security_endpoints():
    """Verify /api/security/commands, /explain, /logs/parse, /ioc/extract, /vulnerability/analyze."""
    # List commands
    res_cmds = client.get("/api/security/commands")
    assert res_cmds.status_code == 200
    assert len(res_cmds.json()) >= 10

    # Explain command
    res_exp = client.post("/api/security/commands/explain", json={"query": "how do I view open network listening ports"})
    assert res_exp.status_code == 200
    assert "matched_commands" in res_exp.json()

    # Parse logs
    res_logs = client.post("/api/security/logs/parse", json={"log_data": "Failed password for root from 192.168.1.100 port 22 ssh2"})
    assert res_logs.status_code == 200
    assert res_logs.json()["total_lines"] == 1

    # Extract IOCs
    res_iocs = client.post("/api/security/ioc/extract", json={"text": "Observed malicious traffic to 203.0.113.50 associated with CVE-2023-38606."})
    assert res_iocs.status_code == 200
    assert res_iocs.json()["ioc_count"] >= 2

    # Vulnerability analysis
    res_vuln = client.post("/api/security/vulnerability/analyze", json={"text": "Application accepts untrusted user input directly into SQL query string."})
    assert res_vuln.status_code == 200
    assert len(res_vuln.json()["mapped_vulnerabilities"]) >= 1


# =====================================================================
# 7. RAG Endpoints
# =====================================================================

def test_rag_endpoints():
    """Verify /api/rag/health, /documents, /index, /query."""
    # Health
    res_health = client.get("/api/rag/health")
    assert res_health.status_code == 200

    # Index
    doc_content = b"Enterprise Access Control Policy:\nAll SSH access requires ED25519 keys."
    files = {"file": ("ssh_policy.txt", io.BytesIO(doc_content), "text/plain")}
    res_idx = client.post("/api/rag/index", files=files)
    assert res_idx.status_code == 200
    assert res_idx.json()["status"] in ["indexed", "duplicate"]

    # Documents List
    res_docs = client.get("/api/rag/documents")
    assert res_docs.status_code == 200

    # Query
    res_q = client.post("/api/rag/query", json={"query": "What are the SSH key requirements?", "top_k": 2})
    assert res_q.status_code == 200
    assert "formatted_context" in res_q.json()


# =====================================================================
# 8. Error Handling & Validation Tests
# =====================================================================

def test_custom_404_handler():
    """Verify non-existent routes return structured JSON error instead of default HTML."""
    response = client.get("/api/invalid_path_404_test")
    assert response.status_code == 404
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "NOT_FOUND"
    assert "X-Request-ID" in response.headers


def test_422_validation_error_handler():
    """Verify invalid payloads return structured validation error envelope."""
    response = client.post("/api/chat", json={"invalid_field": 123})
    assert response.status_code == 422
    data = response.json()
    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"
    assert "details" in data["error"]


if __name__ == "__main__":
    t0 = time.perf_counter()

    test_root_endpoint()
    print("[PASS] test_root_endpoint")

    test_basic_health_probe()
    print("[PASS] test_basic_health_probe")

    test_detailed_system_health_matrix()
    print("[PASS] test_detailed_system_health_matrix")

    test_chat_health_probes()
    print("[PASS] test_chat_health_probes")

    test_chat_synchronous_endpoint()
    print("[PASS] test_chat_synchronous_endpoint")

    test_chat_streaming_sse_endpoint()
    print("[PASS] test_chat_streaming_sse_endpoint")

    test_blindspot_endpoints()
    print("[PASS] test_blindspot_endpoints")

    test_autopatch_endpoints()
    print("[PASS] test_autopatch_endpoints")

    test_vision_endpoints()
    print("[PASS] test_vision_endpoints")

    test_threat_intel_endpoints()
    print("[PASS] test_threat_intel_endpoints")

    test_apk_endpoints()
    print("[PASS] test_apk_endpoints")

    test_security_endpoints()
    print("[PASS] test_security_endpoints")

    test_rag_endpoints()
    print("[PASS] test_rag_endpoints")

    test_custom_404_handler()
    print("[PASS] test_custom_404_handler")

    test_422_validation_error_handler()
    print("[PASS] test_422_validation_error_handler")

    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"\nAll Step 7 Integration tests passed successfully in {elapsed_ms:.2f} ms!")
