"""
Step 2 Verification Test Suite for CyberSecureGPT Traditional NLP & Intent Classifier
"""

import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import time
from app.nlp.intent_classifier import FastIntentClassifier
from app.nlp.intent_types import IntentType, ResponseStyle
from app.nlp.ioc_patterns import IOCPatterns
from app.nlp.entity_extractor import EntityExtractor
from app.nlp.text_processor import TextProcessor


def test_greetings():
    test_cases = ["hi", "hello", "hiii", "hello bro", "thanks", "bye", "good morning"]
    for prompt in test_cases:
        res = FastIntentClassifier.classify_with_confidence(prompt)
        assert res.intent == IntentType.GREETING, f"Expected GREETING for '{prompt}', got {res.intent}"
        assert res.confidence >= 0.90
        assert res.response_style == ResponseStyle.CONVERSATIONAL.value
        assert res.processing_time_ms < 50.0  # Fast deterministic speed


def test_small_talk():
    test_cases = ["how are you?", "what's up", "who are you", "what can you do"]
    for prompt in test_cases:
        res = FastIntentClassifier.classify_with_confidence(prompt)
        assert res.intent == IntentType.SMALL_TALK, f"Expected SMALL_TALK for '{prompt}', got {res.intent}"
        assert res.confidence >= 0.85
        assert res.response_style == ResponseStyle.CONVERSATIONAL.value


def test_quick_questions():
    test_cases = [
        "what is hacking?",
        "define phishing",
        "what is SQL injection?",
        "what is malware?",
        "what does XSS mean?",
        "who is a penetration tester?",
    ]
    for prompt in test_cases:
        res = FastIntentClassifier.classify_with_confidence(prompt)
        assert res.intent == IntentType.QUICK_QUESTION, f"Expected QUICK_QUESTION for '{prompt}', got {res.intent}"
        assert res.confidence >= 0.80
        assert res.response_style == ResponseStyle.CONCISE.value


def test_detailed_explanations():
    test_cases = [
        "explain SQL injection in detail",
        "teach me XSS step by step",
        "deep dive into buffer overflow attacks",
        "give me a complete guide on privilege escalation",
        "explain zero-day vulnerabilities deeply",
    ]
    for prompt in test_cases:
        res = FastIntentClassifier.classify_with_confidence(prompt)
        assert res.intent == IntentType.DETAILED_EXPLANATION, f"Expected DETAILED_EXPLANATION for '{prompt}', got {res.intent}"
        assert res.confidence >= 0.85
        assert res.response_style == ResponseStyle.DETAILED.value


def test_cybersecurity_modules():
    cases = [
        ("analyze this log", IntentType.CYBERSECURITY_ANALYSIS),
        ("investigate this network output", IntentType.CYBERSECURITY_ANALYSIS),
        ("analyze this APK", IntentType.APK_ANALYSIS),
        ("scan this apk", IntentType.APK_ANALYSIS),
        ("fix this vulnerable code", IntentType.AUTOPATCH),
        ("patch this code", IntentType.AUTOPATCH),
        ("analyze my nmap output", IntentType.BLINDSPOT),
        ("find blind spots in this scan", IntentType.BLINDSPOT),
        ("help me solve this CTF", IntentType.CTF),
        ("find the flag for this challenge", IntentType.CTF),
        ("give me nmap commands", IntentType.LINUX_COMMAND),
        ("how do I use tcpdump", IntentType.LINUX_COMMAND),
    ]
    for prompt, expected_intent in cases:
        res = FastIntentClassifier.classify_with_confidence(prompt)
        assert res.intent == expected_intent, f"Expected {expected_intent} for '{prompt}', got {res.intent}"
        assert res.confidence >= 0.85


def test_ioc_extraction_and_threat_intel():
    # Standalone IOC inputs
    ioc_prompts = [
        ("192.168.1.10", "ipv4", "192.168.1.10"),
        ("CVE-2025-12345", "cve", "CVE-2025-12345"),
        ("44d88612fea8a8f36de82e1278abb02f", "md5", "44d88612fea8a8f36de82e1278abb02f"),
        ("https://example.com", "url", "https://example.com"),
    ]
    for prompt, expected_type, expected_val in ioc_prompts:
        res = FastIntentClassifier.classify_with_confidence(prompt)
        assert res.intent == IntentType.THREAT_INTELLIGENCE, f"Expected THREAT_INTELLIGENCE for standalone IOC '{prompt}', got {res.intent}"
        assert len(res.iocs) >= 1
        assert any(ioc.type == expected_type for ioc in res.iocs)
        assert any(ioc.value == expected_val for ioc in res.iocs)


def test_entity_extraction():
    prompt = "Use nmap and tcpdump to find SQL Injection vulnerabilities and check payload.apk"
    entities = EntityExtractor.extract(prompt)
    tools = [e.value for e in entities if e.type == "tool"]
    vulns = [e.value for e in entities if e.type == "vulnerability"]
    files = [e.value for e in entities if e.type == "file_artifact"]

    assert "nmap" in tools
    assert "tcpdump" in tools
    assert "sql injection" in vulns
    assert "payload.apk" in files


def test_empty_and_malformed_input():
    empty_res = FastIntentClassifier.classify_with_confidence("")
    assert empty_res.intent == IntentType.UNKNOWN
    assert empty_res.confidence == 0.0

    whitespace_res = FastIntentClassifier.classify_with_confidence("     \n\t   ")
    assert whitespace_res.intent == IntentType.UNKNOWN

    gibberish_res = FastIntentClassifier.classify_with_confidence("asdkjhasd9872134kjahsd")
    assert gibberish_res.intent == IntentType.UNKNOWN


def run_benchmark():
    test_prompts = [
        "hi", "hello", "hiii", "how are you?",
        "what is hacking?", "define phishing", "what is SQL injection?",
        "explain SQL injection in detail", "teach me XSS step by step",
        "analyze this log", "investigate this IP",
        "analyze this APK", "fix this vulnerable code",
        "analyze my nmap output", "help me solve this CTF",
        "give me nmap commands", "CVE-2025-12345",
        "https://example.com", "192.168.1.10",
        "44d88612fea8a8f36de82e1278abb02f", "thanks", "bye",
    ]
    print("\n--- DETAILED PROMPT BENCHMARK & CLASSIFICATION REPORT ---")
    total_time = 0.0
    for p in test_prompts:
        res = FastIntentClassifier.classify_with_confidence(p)
        total_time += res.processing_time_ms
        ioc_str = f"iocs={[i.value for i in res.iocs]}" if res.iocs else ""
        ent_str = f"entities={[e.value for e in res.entities]}" if res.entities else ""
        extra = f" | {ioc_str} {ent_str}".strip()
        print(f"[{res.processing_time_ms:6.3f} ms] '{p:<36}' -> {res.intent.value:<24} (conf: {res.confidence:.2f}, style: {res.response_style}) {extra}")

    avg_time = total_time / len(test_prompts)
    print(f"\nBenchmark completed for {len(test_prompts)} prompts. Average classification latency: {avg_time:.3f} ms per query.")


if __name__ == "__main__":
    print("Running Step 2 NLP & Intent Classifier Tests...")
    t0 = time.perf_counter()

    test_greetings()
    print("[PASS] test_greetings")

    test_small_talk()
    print("[PASS] test_small_talk")

    test_quick_questions()
    print("[PASS] test_quick_questions")

    test_detailed_explanations()
    print("[PASS] test_detailed_explanations")

    test_cybersecurity_modules()
    print("[PASS] test_cybersecurity_modules")

    test_ioc_extraction_and_threat_intel()
    print("[PASS] test_ioc_extraction_and_threat_intel")

    test_entity_extraction()
    print("[PASS] test_entity_extraction")

    test_empty_and_malformed_input()
    print("[PASS] test_empty_and_malformed_input")

    total_elapsed = (time.perf_counter() - t0) * 1000
    print(f"\nAll Step 2 assertion tests passed in {total_elapsed:.2f} ms total!")

    run_benchmark()
