"""
Test Mode Routing Fix - Verify Retrieval/Generative/Compare modes call correct pipelines.

This test verifies the fix for the mode routing bug where all modes were returning
retrieval-style responses. Now each mode should call its independent pipeline.
"""

import requests
import json
from colorama import init, Fore, Style

init(autoreset=True)

BASE = "http://127.0.0.1:8001"

def print_header(text):
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}{text}")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")

def print_success(text):
    print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")

def print_error(text):
    print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")

def print_info(text):
    print(f"{Fore.YELLOW}→ {text}{Style.RESET_ALL}")

def register_and_login():
    """Register user and return auth token."""
    import time
    email = f"modetest{int(time.time())}@example.com"
    
    # Register
    reg_response = requests.post(f"{BASE}/auth/register", json={
        "email": email,
        "password": "testpass123"
    })
    
    # Login
    response = requests.post(f"{BASE}/auth/login", json={
        "email": email,
        "password": "testpass123"
    })
    
    if response.status_code == 200:
        return response.json()["access_token"]
    else:
        raise Exception(f"Login failed: {response.text}")

def test_mode_routing():
    """Test that each mode calls its respective pipeline."""
    
    print_header("MODE ROUTING TEST - Fix Verification")
    
    # Authenticate
    print_info("Authenticating...")
    token = register_and_login()
    headers = {"Authorization": f"Bearer {token}"}
    print_success("Authenticated")
    
    test_question = "What are the library hours?"
    
    # Test 1: RETRIEVAL mode
    print_header("TEST 1: RETRIEVAL MODE")
    print_info(f"Question: {test_question}")
    
    r1 = requests.post(f"{BASE}/conversations", headers=headers, 
                       json={"title": "Retrieval Test", "mode": "retrieval"})
    conv1_id = r1.json()["id"]
    
    r1_msg = requests.post(f"{BASE}/conversations/{conv1_id}/messages", headers=headers,
                          json={"question": test_question, "mode": "retrieval"})
    
    if r1_msg.status_code == 200:
        response1 = r1_msg.json()["assistant_message"]
        print_success(f"Status: {r1_msg.status_code}")
        print_info(f"Mode returned: {response1.get('mode')}")
        print_info(f"Has 'data' field: {bool(response1.get('data'))}")
        
        if response1.get("data"):
            data = response1["data"]
            print_info(f"Source: {data.get('source')}")
            print_info(f"Confidence: {data.get('confidence')}")
            print_info(f"Answer preview: {data.get('answer', '')[:100]}...")
            
            # Verify it's retrieval
            if response1.get('mode') == 'retrieval' and data.get('source') in ['retrieval', 'faq', 'fallback']:
                print_success("✓ RETRIEVAL mode working correctly!")
            else:
                print_error(f"✗ Expected mode='retrieval', source in ['retrieval','faq','fallback'], got mode={response1.get('mode')}, source={data.get('source')}")
    else:
        print_error(f"Request failed: {r1_msg.status_code} - {r1_msg.text}")
    
    # Test 2: GENERATIVE mode
    print_header("TEST 2: GENERATIVE MODE")
    print_info(f"Question: {test_question}")
    
    r2 = requests.post(f"{BASE}/conversations", headers=headers,
                       json={"title": "Generative Test", "mode": "generative"})
    conv2_id = r2.json()["id"]
    
    r2_msg = requests.post(f"{BASE}/conversations/{conv2_id}/messages", headers=headers,
                          json={"question": test_question, "mode": "generative"})
    
    if r2_msg.status_code == 200:
        response2 = r2_msg.json()["assistant_message"]
        print_success(f"Status: {r2_msg.status_code}")
        print_info(f"Mode returned: {response2.get('mode')}")
        print_info(f"Has 'data' field: {bool(response2.get('data'))}")
        
        if response2.get("data"):
            data = response2["data"]
            print_info(f"Model name: {data.get('model_name')}")
            print_info(f"Model dataset: {data.get('model_dataset', '')[:60]}...")
            print_info(f"Answer preview: {data.get('answer', '')[:100]}...")
            
            # Verify it's generative
            if response2.get('mode') == 'generative' and data.get('model_name'):
                print_success("✓ GENERATIVE mode working correctly!")
            else:
                print_error(f"✗ Expected mode='generative' with model_name, got mode={response2.get('mode')}")
    else:
        print_error(f"Request failed: {r2_msg.status_code} - {r2_msg.text}")
    
    # Test 3: COMPARE mode
    print_header("TEST 3: COMPARE MODE")
    print_info(f"Question: {test_question}")
    
    r3 = requests.post(f"{BASE}/conversations", headers=headers,
                       json={"title": "Compare Test", "mode": "compare"})
    conv3_id = r3.json()["id"]
    
    r3_msg = requests.post(f"{BASE}/conversations/{conv3_id}/messages", headers=headers,
                          json={"question": test_question, "mode": "compare"})
    
    if r3_msg.status_code == 200:
        response3 = r3_msg.json()["assistant_message"]
        print_success(f"Status: {r3_msg.status_code}")
        print_info(f"Mode returned: {response3.get('mode')}")
        print_info(f"Has 'data' field: {bool(response3.get('data'))}")
        
        if response3.get("data"):
            data = response3["data"]
            print_info(f"Comparison status: {data.get('comparison_status')}")
            print_info(f"Has retrieval_result: {bool(data.get('retrieval_result'))}")
            print_info(f"Has generative_result: {bool(data.get('generative_result'))}")
            
            # Verify it's compare
            if (response3.get('mode') == 'compare' and 
                data.get('retrieval_result') and 
                data.get('generative_result')):
                print_success("✓ COMPARE mode working correctly!")
            else:
                print_error(f"✗ Expected mode='compare' with both results, got mode={response3.get('mode')}")
    else:
        print_error(f"Request failed: {r3_msg.status_code} - {r3_msg.text}")
    
    # Test 4: MODE SWITCHING in same conversation
    print_header("TEST 4: MODE SWITCHING IN SAME CONVERSATION")
    print_info("Creating conversation with 'retrieval' mode, then switching to 'generative'")
    
    r4 = requests.post(f"{BASE}/conversations", headers=headers,
                       json={"title": "Mode Switch Test", "mode": "retrieval"})
    conv4_id = r4.json()["id"]
    
    # First message: retrieval (matches conversation mode)
    print_info("Sending message with mode='retrieval'...")
    r4a = requests.post(f"{BASE}/conversations/{conv4_id}/messages", headers=headers,
                       json={"question": test_question, "mode": "retrieval"})
    
    if r4a.status_code == 200:
        resp4a = r4a.json()["assistant_message"]
        mode_a = resp4a.get('mode')
        print_success(f"First message mode: {mode_a}")
        
        # Second message: generative (overrides conversation mode)
        print_info("Sending message with mode='generative' (override)...")
        r4b = requests.post(f"{BASE}/conversations/{conv4_id}/messages", headers=headers,
                           json={"question": "Tell me about campus facilities", "mode": "generative"})
        
        if r4b.status_code == 200:
            resp4b = r4b.json()["assistant_message"]
            mode_b = resp4b.get('mode')
            print_success(f"Second message mode: {mode_b}")
            
            if mode_a == 'retrieval' and mode_b == 'generative':
                print_success("✓ MODE SWITCHING working correctly!")
            else:
                print_error(f"✗ Expected mode switch from retrieval→generative, got {mode_a}→{mode_b}")
        else:
            print_error(f"Second message failed: {r4b.status_code} - {r4b.text}")
    else:
        print_error(f"First message failed: {r4a.status_code} - {r4a.text}")
    
    print_header("TEST COMPLETE")
    print(f"\n{Fore.GREEN}All mode routing tests completed!")
    print(f"{Fore.YELLOW}Next step: Test in actual browser with Network tab inspection{Style.RESET_ALL}\n")

if __name__ == "__main__":
    try:
        test_mode_routing()
    except Exception as e:
        print_error(f"Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
