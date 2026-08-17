"""
Step 4 Verification Test Suite for CyberSecureGPT Specialized Agents & Agent Router
"""

import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import asyncio
import json
import time
from unittest.mock import AsyncMock, patch

from app.agents import (
    AgentRouter,
    APKAgent,
    AutoPatchAgent,
    BaseAgent,
    BlindSpotAgent,
    CTFAgent,
    CybersecurityAgent,
    GeneralAgent,
    LinuxAgent,
    ReportAgent,
    ThreatIntelAgent,
)
from app.llm.manager import llm_manager
from app.nlp.intent_classifier import FastIntentClassifier
from app.nlp.intent_types import IntentType
from app.schemas.chat import ChatRequest
from app.services.chat_service import chat_service


def test_agent_inheritance_and_properties():
    """Verify all specialized agents inherit from BaseAgent and provide unique identifiers."""
    router = AgentRouter(llm_manager)

    agents = [
        router.general,
        router.cybersecurity,
        router.blindspot,
        router.autopatch,
        router.apk,
        router.threat_intel,
        router.ctf,
        router.linux,
        router.report,
    ]

    for agent in agents:
        assert isinstance(agent, BaseAgent)
        assert agent.name is not None and len(agent.name) > 0
        assert len(agent.supported_intents) >= 1
        assert len(agent.system_prompt) > 20
        # Verify agents do not contain separate LLM clients, but reference LLMManager
        assert agent.llm == llm_manager


def test_intent_to_agent_routing():
    """Verify deterministic IntentType to Agent mapping."""
    router = AgentRouter(llm_manager)

    mappings = [
        (IntentType.GREETING, "general"),
        (IntentType.SMALL_TALK, "general"),
        (IntentType.QUICK_QUESTION, "general"),
        (IntentType.DETAILED_EXPLANATION, "general"),
        (IntentType.UNKNOWN, "general"),
        (IntentType.CYBERSECURITY_ANALYSIS, "cybersecurity"),
        (IntentType.BLINDSPOT, "blindspot"),
        (IntentType.AUTOPATCH, "autopatch"),
        (IntentType.APK_ANALYSIS, "apk"),
        (IntentType.THREAT_INTELLIGENCE, "threat_intel"),
        (IntentType.CTF, "ctf"),
        (IntentType.LINUX_COMMAND, "linux"),
        (IntentType.REPORT_GENERATION, "report"),
    ]

    for intent, expected_agent_name in mappings:
        agent = router.get_agent(intent)
        assert agent.name == expected_agent_name, f"Expected {expected_agent_name} for {intent}, got {agent.name}"

    # Low confidence fallback test
    low_conf_agent = router.get_agent(IntentType.BLINDSPOT, confidence=0.25)
    assert low_conf_agent.name == "general", "Expected fallback to general on low confidence"


def test_end_to_end_intent_classification_to_agent_mapping():
    """Verify user query -> Step 2 FastIntentClassifier -> Step 4 AgentRouter."""
    router = AgentRouter(llm_manager)

    query_agent_cases = [
        ("hi", "general"),
        ("what is hacking?", "general"),
        ("explain hacking in detail", "general"),
        ("analyze this security log", "cybersecurity"),
        ("analyze this nmap output", "blindspot"),
        ("fix this vulnerable Python code", "autopatch"),
        ("analyze this APK", "apk"),
        ("check this CVE", "threat_intel"),
        ("help me solve this CTF challenge", "ctf"),
        ("give me commands to inspect open ports", "linux"),
        ("create a security report from these findings", "report"),
    ]

    for query, expected_agent in query_agent_cases:
        intent_res = FastIntentClassifier.classify_with_confidence(query)
        agent = router.get_agent(intent_res.intent, confidence=intent_res.confidence)
        assert agent.name == expected_agent, f"For query '{query}', expected {expected_agent}, got {agent.name}"


async def test_agent_execution_with_llm_mock():
    """Verify agent execution constructs prompt with specialized system prompt and invokes LLMManager exactly once."""
    router = AgentRouter(llm_manager)

    mock_llm_response = "Mocked specialized agent response."

    with patch.object(llm_manager, "generate", new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = mock_llm_response

        # Test BlindSpotAgent
        res = await router.blindspot.handle(
            message="nmap -sS 192.168.1.1 output: Port 80, 443 open.",
            history=[],
        )

        assert res == mock_llm_response
        assert mock_generate.call_count == 1
        # Check system prompt was passed
        args, kwargs = mock_generate.call_args
        assert "Blind Spot" in kwargs.get("system_prompt", "")


async def test_chat_service_agent_streaming():
    """Verify ChatService streams through the resolved specialized agent."""
    req = ChatRequest(
        message="fix this vulnerable SQL code",
        conversation_id="test_agent_stream_id",
    )

    mock_tokens = ["## Vulnerability\n", "SQL Injection", "\n### Fix\n", "cursor.execute(sql, params)"]

    async def mock_agent_stream(*args, **kwargs):
        for token in mock_tokens:
            yield token

    with patch.object(llm_manager.provider, "stream", side_effect=mock_agent_stream):
        events = []
        async for sse_line in chat_service.chat_stream(req):
            events.append(sse_line)

        assert len(events) >= 4
        # Verify done event contains accumulated text
        done_events = [json.loads(e.replace("data: ", "").strip()) for e in events if '"type": "done"' in e]
        assert len(done_events) == 1
        assert "SQL Injection" in done_events[0]["text"]


async def run_async_tests():
    print("Running Step 4 Async Agent Tests...")
    await test_agent_execution_with_llm_mock()
    print("[PASS] test_agent_execution_with_llm_mock")

    await test_chat_service_agent_streaming()
    print("[PASS] test_chat_service_agent_streaming")


if __name__ == "__main__":
    t0 = time.perf_counter()

    test_agent_inheritance_and_properties()
    print("[PASS] test_agent_inheritance_and_properties")

    test_intent_to_agent_routing()
    print("[PASS] test_intent_to_agent_routing")

    test_end_to_end_intent_classification_to_agent_mapping()
    print("[PASS] test_end_to_end_intent_classification_to_agent_mapping")

    asyncio.run(run_async_tests())

    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"\nAll Step 4 tests passed successfully in {elapsed_ms:.2f} ms!")
