"""Simple manual endpoint test."""
import requests
import json

API_BASE = "http://localhost:8000"

print("=" * 80)
print("SIMPLE ENDPOINT TEST")
print("=" * 80)

# Test 1: Retrieval
print("\n1. Testing /chat/retrieval")
r = requests.post(f"{API_BASE}/chat/retrieval", json={"question": "What are the library timings?"})
print(f"Status: {r.status_code}")
data = r.json()
print(f"Answer: {data['answer'][:80]}...")
print(f"Mode: {data['mode']}")
print(f"Confidence: {data['confidence']}")

# Test 2: Model Status
print("\n2. Testing /models/status")
r = requests.get(f"{API_BASE}/models/status")
print(f"Status: {r.status_code}")
data = r.json()
print(f"Retrieval available: {data['retrieval_available']}")
print(f"Generative loaded: {data['generative_model_loaded']}")

# Test 3: Generative
print("\n3. Testing /chat/generative")
try:
    r = requests.post(f"{API_BASE}/chat/generative", json={"question": "Hello, how are you?"}, timeout=30)
    print(f"Status: {r.status_code}")
    data = r.json()
    if r.status_code == 200:
        print(f"Answer: {data['answer']}")
        print(f"Model: {data['model_name']}")
        print(f"Response time: {data['response_time_ms']}ms")
    else:
        print(f"Error: {data.get('detail')}")
except Exception as e:
    print(f"Exception: {e}")

# Test 4: Comparison
print("\n4. Testing /chat/compare")
try:
    r = requests.post(f"{API_BASE}/chat/compare", json={"question": "What are the library timings?"}, timeout=30)
    print(f"Status: {r.status_code}")
    data = r.json()
    print(f"Comparison status: {data['comparison_status']}")
    if data.get('retrieval_result'):
        print(f"Retrieval answer: {data['retrieval_result']['answer'][:60]}...")
    if data.get('generative_result'):
        print(f"Generative answer: {data['generative_result']['answer'][:60]}...")
except Exception as e:
    print(f"Exception: {e}")

print("\n" + "=" * 80)
