"""
Test script for CyberSecureGPT FastAPI backend
Run: python test_backend.py
"""
import requests
import json
from datetime import datetime


def test_short_chat_route():
    """Regression test for the frontend-facing /chat endpoint."""
    try:
        response = requests.post(f"{BASE_URL}/chat", json={"message": "Hello"}, timeout=10)
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code < 400
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api"

def test_health():
    """Test health check endpoint"""
    print("\n🏥 Testing Health Endpoint...")
    try:
        response = requests.get(f"{API_BASE}/health")
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_version():
    """Test version endpoint"""
    print("\n📊 Testing Version Endpoint...")
    try:
        response = requests.get(f"{API_BASE}/version")
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_create_conversation():
    """Test conversation creation"""
    print("\n💬 Testing Conversation Creation...")
    try:
        response = requests.post(f"{API_BASE}/chat/conversations")
        print(f"✅ Status: {response.status_code}")
        data = response.json()
        print(f"✅ Response: {json.dumps(data, indent=2)}")
        return data.get("id")
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_send_message(conv_id):
    """Test sending a chat message"""
    print("\n📨 Testing Chat Message...")
    try:
        payload = {
            "message": "What is cybersecurity?",
            "conversation_id": conv_id,
            "agent_type": "learning"
        }
        response = requests.post(f"{API_BASE}/chat/message", json=payload)
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_list_conversations():
    """Test listing conversations"""
    print("\n📋 Testing List Conversations...")
    try:
        response = requests.get(f"{API_BASE}/chat/conversations")
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_agent_types():
    """Test getting agent types"""
    print("\n🤖 Testing Agent Types...")
    try:
        response = requests.get(f"{API_BASE}/agents/types")
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_query_agent():
    """Test querying an agent"""
    print("\n🧠 Testing Agent Query...")
    try:
        payload = {
            "query": "What are the OWASP Top 10?",
            "agent_type": "learning"
        }
        response = requests.post(f"{API_BASE}/agents/query", json=payload)
        print(f"✅ Status: {response.status_code}")
        print(f"✅ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 CyberSecureGPT FastAPI Backend Tests")
    print("=" * 60)
    
    # Wait for server
    print("\n⏳ Waiting for server... (make sure to run: uvicorn backend.main:app --reload)")
    
    import time
    time.sleep(2)
    
    # Run tests
    tests_passed = 0
    tests_failed = 0
    
    if test_short_chat_route():
        tests_passed += 1
    else:
        tests_failed += 1

    if test_health():
        tests_passed += 1
    else:
        tests_failed += 1
    
    if test_version():
        tests_passed += 1
    else:
        tests_failed += 1
    
    conv_id = test_create_conversation()
    if conv_id:
        tests_passed += 1
    else:
        tests_failed += 1
    
    if conv_id and test_send_message(conv_id):
        tests_passed += 1
    else:
        tests_failed += 1
    
    if test_list_conversations():
        tests_passed += 1
    else:
        tests_failed += 1
    
    if test_agent_types():
        tests_passed += 1
    else:
        tests_failed += 1
    
    if test_query_agent():
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 Test Summary")
    print("=" * 60)
    print(f"✅ Passed: {tests_passed}")
    print(f"❌ Failed: {tests_failed}")
    print(f"📈 Total: {tests_passed + tests_failed}")
    print("=" * 60)
