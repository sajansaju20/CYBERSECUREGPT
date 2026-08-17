"""
Comprehensive backend testing for CyberSecureGPT
Tests all core functionality with various scenarios
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api"

# Color codes for output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

tests_passed = 0
tests_failed = 0


def log_test(name, status, message=""):
    """Log test result"""
    global tests_passed, tests_failed
    symbol = f"{GREEN}✅{RESET}" if status else f"{RED}❌{RESET}"
    if status:
        tests_passed += 1
    else:
        tests_failed += 1
    print(f"{symbol} {name}")
    if message:
        print(f"   {BLUE}→{RESET} {message}")


def test_api_availability():
    """Test if API is available"""
    print(f"\n{YELLOW}Testing API Availability{RESET}")
    try:
        response = requests.get(BASE_URL, timeout=5)
        log_test("API Root", response.status_code == 200)
        return True
    except Exception as e:
        log_test("API Root", False, str(e))
        return False


def test_health_comprehensive():
    """Comprehensive health check"""
    print(f"\n{YELLOW}Testing Health Endpoints{RESET}")
    
    # Health status
    try:
        response = requests.get(f"{API_BASE}/health")
        data = response.json()
        log_test("Health Endpoint", response.status_code == 200)
        log_test("  - Status field exists", "status" in data, data.get("status"))
        log_test("  - Services check", "services" in data, f"{len(data.get('services', {}))} services")
    except Exception as e:
        log_test("Health Endpoint", False, str(e))
    
    # Version
    try:
        response = requests.get(f"{API_BASE}/version")
        log_test("Version Endpoint", response.status_code == 200, response.json().get("version"))
    except Exception as e:
        log_test("Version Endpoint", False, str(e))


def test_conversations():
    """Test conversation management"""
    print(f"\n{YELLOW}Testing Conversation Management{RESET}")
    
    conv_id = None
    
    # Create conversation
    try:
        response = requests.post(f"{API_BASE}/chat/conversations")
        log_test("Create Conversation", response.status_code == 200)
        conv_id = response.json().get("id")
        log_test("  - ID generated", conv_id is not None, f"ID: {conv_id}")
    except Exception as e:
        log_test("Create Conversation", False, str(e))
    
    # List conversations
    try:
        response = requests.get(f"{API_BASE}/chat/conversations")
        log_test("List Conversations", response.status_code == 200, f"Found {len(response.json())} conversation(s)")
    except Exception as e:
        log_test("List Conversations", False, str(e))
    
    # Get specific conversation
    if conv_id:
        try:
            response = requests.get(f"{API_BASE}/chat/conversations/{conv_id}")
            log_test("Get Conversation", response.status_code == 200)
        except Exception as e:
            log_test("Get Conversation", False, str(e))
    
    return conv_id


def test_chat_messages(conv_id):
    """Test chat messaging"""
    print(f"\n{YELLOW}Testing Chat Messages{RESET}")
    
    if not conv_id:
        log_test("Chat Messages", False, "No conversation ID")
        return
    
    test_messages = [
        {
            "message": "What is cybersecurity?",
            "agent_type": "general",
            "description": "General query"
        },
        {
            "message": "How do I learn cybersecurity?",
            "agent_type": "learning",
            "description": "Learning agent"
        },
        {
            "message": "What's a career path in cybersecurity?",
            "agent_type": "career",
            "description": "Career agent"
        },
        {
            "message": "How do I investigate a breach?",
            "agent_type": "investigation",
            "description": "Investigation agent"
        }
    ]
    
    for test in test_messages:
        try:
            payload = {
                "message": test["message"],
                "conversation_id": conv_id,
                "agent_type": test["agent_type"]
            }
            response = requests.post(f"{API_BASE}/chat/message", json=payload)
            success = response.status_code == 200
            log_test(f"Chat - {test['description']}", success)
            
            if success:
                data = response.json()
                response_len = len(data.get("message", ""))
                log_test(f"  - Response received", response_len > 0, f"{response_len} chars")
        except Exception as e:
            log_test(f"Chat - {test['description']}", False, str(e))


def test_agent_endpoints():
    """Test agent endpoints"""
    print(f"\n{YELLOW}Testing Agent Endpoints{RESET}")
    
    # Agent types
    try:
        response = requests.get(f"{API_BASE}/agents/types")
        log_test("Agent Types", response.status_code == 200)
        agents = response.json().get("agents", [])
        log_test(f"  - Agent count", len(agents) >= 3, f"Found {len(agents)} agents")
    except Exception as e:
        log_test("Agent Types", False, str(e))
    
    # Career agent
    try:
        payload = {"query": "How to start in cybersecurity?", "agent_type": "career"}
        response = requests.post(f"{API_BASE}/agents/career", json=payload)
        log_test("Career Agent", response.status_code == 200)
    except Exception as e:
        log_test("Career Agent", False, str(e))
    
    # Learning agent
    try:
        payload = {"query": "Explain SSL/TLS", "agent_type": "learning"}
        response = requests.post(f"{API_BASE}/agents/learning", json=payload)
        log_test("Learning Agent", response.status_code == 200)
    except Exception as e:
        log_test("Learning Agent", False, str(e))
    
    # Investigation agent
    try:
        payload = {"query": "How to respond to an incident?", "agent_type": "investigation"}
        response = requests.post(f"{API_BASE}/agents/investigation", json=payload)
        log_test("Investigation Agent", response.status_code == 200)
    except Exception as e:
        log_test("Investigation Agent", False, str(e))
    
    # General query
    try:
        payload = {"query": "What is zero-trust?"}
        response = requests.post(f"{API_BASE}/agents/query", json=payload)
        log_test("General Query", response.status_code == 200)
    except Exception as e:
        log_test("General Query", False, str(e))


def test_pdf_endpoints():
    """Test PDF endpoints (structure only, no actual upload)"""
    print(f"\n{YELLOW}Testing PDF Endpoints Structure{RESET}")
    
    try:
        response = requests.get(f"{API_BASE}/pdf/list")
        log_test("PDF List", response.status_code == 200)
        data = response.json()
        log_test("  - Response format", "total" in data and "pdfs" in data)
    except Exception as e:
        log_test("PDF List", False, str(e))


def test_error_handling():
    """Test error handling"""
    print(f"\n{YELLOW}Testing Error Handling{RESET}")
    
    # Invalid conversation ID
    try:
        response = requests.get(f"{API_BASE}/chat/conversations/invalid-id")
        log_test("Invalid Conversation", response.status_code == 404, "Returns 404 as expected")
    except Exception as e:
        log_test("Invalid Conversation", False, str(e))
    
    # Missing required field
    try:
        response = requests.post(f"{API_BASE}/chat/message", json={"agent_type": "general"})
        log_test("Missing Required Field", response.status_code in [400, 422], "Returns error status")
    except Exception as e:
        log_test("Missing Required Field", False, str(e))


def run_all_tests():
    """Run all tests"""
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}🧪 CyberSecureGPT Backend Comprehensive Test Suite{RESET}")
    print(f"{BLUE}{'='*70}{RESET}")
    
    # Wait for server
    print(f"\n{YELLOW}Checking server availability...{RESET}")
    for i in range(5):
        try:
            requests.get(BASE_URL, timeout=2)
            print(f"{GREEN}✅ Server is ready{RESET}\n")
            break
        except:
            if i < 4:
                print(f"⏳ Retry {i+1}/4...")
                time.sleep(1)
            else:
                print(f"{RED}❌ Server not available{RESET}")
                return
    
    # Run tests
    if not test_api_availability():
        return
    
    test_health_comprehensive()
    conv_id = test_conversations()
    test_chat_messages(conv_id)
    test_agent_endpoints()
    test_pdf_endpoints()
    test_error_handling()
    
    # Summary
    total = tests_passed + tests_failed
    pass_rate = (tests_passed / total * 100) if total > 0 else 0
    
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}📊 Test Summary{RESET}")
    print(f"{BLUE}{'='*70}{RESET}")
    print(f"{GREEN}✅ Passed: {tests_passed}{RESET}")
    print(f"{RED}❌ Failed: {tests_failed}{RESET}")
    print(f"{BLUE}📈 Total: {total}{RESET}")
    print(f"{BLUE}📊 Pass Rate: {pass_rate:.1f}%{RESET}")
    print(f"{BLUE}{'='*70}{RESET}\n")
    
    if tests_failed == 0:
        print(f"{GREEN}🎉 ALL TESTS PASSED!{RESET}\n")
    else:
        print(f"{YELLOW}⚠️ Some tests failed{RESET}\n")


if __name__ == "__main__":
    run_all_tests()
