"""
Step 3 Verification Test Suite for CyberSecureGPT Ollama Provider & Streaming SSE Engine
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

from app.llm.base import BaseLLMProvider
from app.llm.manager import LLMManager, llm_manager
from app.llm.ollama import OllamaProvider
from app.llm.streaming import (
    format_sse_event,
    sse_chunk,
    sse_cursor,
    sse_done,
    sse_error,
    sse_fallback,
    sse_start,
)
from app.schemas.chat import ChatRequest
from app.schemas.common import RequestTimingMetrics
from app.services.chat_service import chat_service


def test_provider_interface():
    """Verify OllamaProvider implements BaseLLMProvider."""
    assert issubclass(OllamaProvider, BaseLLMProvider)
    assert llm_manager.provider_name() == "ollama"
    assert "qwen" in llm_manager.model_name() or "mistral" in llm_manager.model_name()


def test_sse_formatter_json_safety():
    """Verify SSE formatter handles unicode, markdown, code, newlines, and emojis safely."""
    # 1. Start event
    start_str = sse_start("conv_123", "req_456")
    assert start_str.startswith("data: ")
    assert start_str.endswith("\n\n")
    start_obj = json.loads(start_str.replace("data: ", "").strip())
    assert start_obj["type"] == "start"
    assert start_obj["conversation_id"] == "conv_123"

    # 2. Chunk event with Markdown & Code
    markdown_chunk = "```python\n# SQLi prevention\ncursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))\n```"
    chunk_str = sse_chunk(markdown_chunk, "conv_123")
    chunk_obj = json.loads(chunk_str.replace("data: ", "").strip())
    assert chunk_obj["type"] == "chunk"
    assert chunk_obj["delta"] == markdown_chunk

    # 3. Unicode & Emoji chunk
    emoji_chunk = "Explain phishing 👋 🔒 🛡️ — Security alert!"
    emoji_str = sse_chunk(emoji_chunk)
    emoji_obj = json.loads(emoji_str.replace("data: ", "").strip())
    assert emoji_obj["delta"] == emoji_chunk

    # 4. Done event with Timing
    timing = RequestTimingMetrics(
        intent_latency_ms=0.18,
        time_to_first_token_ms=120.5,
        generation_latency_ms=450.2,
        total_latency_ms=570.88,
    )
    done_str = sse_done("Full text here", "conv_123", timing)
    done_obj = json.loads(done_str.replace("data: ", "").strip())
    assert done_obj["type"] == "done"
    assert done_obj["text"] == "Full text here"
    assert done_obj["timing"]["total_latency_ms"] == 570.88

    # 5. Error event
    err_str = sse_error("Local AI model is offline", "conv_123", "LLM_OFFLINE")
    err_obj = json.loads(err_str.replace("data: ", "").strip())
    assert err_obj["type"] == "error"
    assert err_obj["message"] == "Local AI model is offline"
    assert err_obj["error"] == "Local AI model is offline"  # Legacy compatibility


async def test_ollama_health():
    """Verify Ollama health check returns structured dict and does not crash."""
    health_res = await llm_manager.health()
    assert isinstance(health_res, dict)
    assert "provider" in health_res
    assert health_res["provider"] == "ollama"
    assert "status" in health_res
    assert "model_available" in health_res


async def test_streaming_event_sequence():
    """Verify chat_stream yields the correct sequence of SSE events."""
    # Mock LLM stream chunks
    mock_chunks = ["SQL ", "Injection ", "is ", "a ", "vulnerability."]

    async def mock_stream(*args, **kwargs):
        for chunk in mock_chunks:
            yield chunk

    req = ChatRequest(message="What is SQL injection?", conversation_id="test_stream_seq")

    with patch.object(llm_manager.provider, "stream", side_effect=mock_stream):
        events = []
        async for sse_line in chat_service.chat_stream(req):
            events.append(sse_line)

        assert len(events) >= 4
        # First event is start
        first_event = json.loads(events[0].replace("data: ", "").strip())
        assert first_event["type"] == "start"

        # Second event is cursor typing
        second_event = json.loads(events[1].replace("data: ", "").strip())
        assert second_event["type"] == "cursor"
        assert second_event["state"] == "typing"

        # Middle events are chunks
        chunk_texts = []
        for e_str in events[2:-2]:
            obj = json.loads(e_str.replace("data: ", "").strip())
            if obj.get("type") == "chunk":
                chunk_texts.append(obj["delta"])
        assert "".join(chunk_texts) == "".join(mock_chunks)

        # Penultimate event is done
        done_event = json.loads(events[-2].replace("data: ", "").strip())
        assert done_event["type"] == "done"
        assert done_event["text"] == "".join(mock_chunks)

        # Last event is cursor done
        last_event = json.loads(events[-1].replace("data: ", "").strip())
        assert last_event["type"] == "cursor"
        assert last_event["state"] == "done"


async def test_error_handling_when_ollama_offline():
    """Verify that when Ollama raises an error, clean SSE error is emitted instead of traceback."""
    req = ChatRequest(message="Investigate malware", conversation_id="test_err_seq")

    async def mock_failing_stream(*args, **kwargs):
        raise ConnectionError("Connection to Ollama refused on port 11434")
        yield "Never reached"

    with patch.object(llm_manager.provider, "stream", side_effect=mock_failing_stream):
        events = []
        async for sse_line in chat_service.chat_stream(req):
            events.append(sse_line)

        # Find error event
        error_events = [json.loads(e.replace("data: ", "").strip()) for e in events if '"type": "error"' in e]
        assert len(error_events) >= 1
        assert error_events[0]["type"] == "error"
        assert "unavailable" in error_events[0]["message"].lower() or "error" in error_events[0]["message"].lower()


async def run_all_async_tests():
    print("Running Step 3 Async Tests...")
    await test_ollama_health()
    print("[PASS] test_ollama_health")

    await test_streaming_event_sequence()
    print("[PASS] test_streaming_event_sequence")

    await test_error_handling_when_ollama_offline()
    print("[PASS] test_error_handling_when_ollama_offline")


if __name__ == "__main__":
    t0 = time.perf_counter()
    test_provider_interface()
    print("[PASS] test_provider_interface")

    test_sse_formatter_json_safety()
    print("[PASS] test_sse_formatter_json_safety")

    asyncio.run(run_all_async_tests())

    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"\nAll Step 3 tests passed successfully in {elapsed_ms:.2f} ms!")
