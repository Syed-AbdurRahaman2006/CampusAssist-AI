"""
Test Compare Mode SMU Checkpoint Fix

Verify that Compare mode uses the SMU FAQ fine-tuned checkpoint (not Cornell)
for its generative response, matching standalone Generative mode exactly.
"""

import requests
import json
from colorama import init, Fore, Style
import time

init(autoreset=True)

BASE = "http://127.0.0.1:8001"

def print_header(text):
    print(f"\n{Fore.CYAN}{'='*80}")
    print(f"{Fore.CYAN}{text}")
    print(f"{Fore.CYAN}{'='*80}{Style.RESET_ALL}")

def print_success(text):
    print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")

def print_error(text):
    print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")

def print_info(text):
    print(f"{Fore.YELLOW}→ {text}{Style.RESET_ALL}")

def print_data(label, value):
    print(f"  {Fore.BLUE}{label}:{Style.RESET_ALL} {value}")

def register_and_login():
    """Register user and return auth token."""
    email = f"comparetest{int(time.time())}@example.com"
    
    # Register
    requests.post(f"{BASE}/auth/register", json={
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

def test_compare_uses_smu():
    """
    Test that Compare mode uses the SMU checkpoint for generative responses.
    
    Verification strategy:
    1. Call standalone /chat/generative endpoint
    2. Call Compare mode via conversation API
    3. Compare model_name and model_dataset fields
    4. Both should use SMU FAQ checkpoint
    """
    
    print_header("COMPARE MODE SMU CHECKPOINT VERIFICATION")
    
    # Authenticate
    print_info("Authenticating...")
    token = register_and_login()
    headers = {"Authorization": f"Bearer {token}"}
    print_success("Authenticated")
    
    test_question = "How can I apply for a scholarship?"
    
    # ========================================================================
    # TEST A: STANDALONE GENERATIVE MODE
    # ========================================================================
    print_header("TEST A: STANDALONE GENERATIVE ENDPOINT")
    print_info(f"Question: {test_question}")
    print_info("Endpoint: POST /chat/generative")
    
    r_standalone = requests.post(
        f"{BASE}/chat/generative",
        json={"question": test_question},
        headers=headers
    )
    
    if r_standalone.status_code != 200:
        print_error(f"Standalone generative failed: {r_standalone.status_code} - {r_standalone.text}")
        return
    
    standalone_data = r_standalone.json()
    
    print_success(f"Status: {r_standalone.status_code}")
    print_data("Model name", standalone_data.get('model_name'))
    print_data("Model dataset", standalone_data.get('model_dataset', '')[:70] + "...")
    print_data("Answer preview", standalone_data.get('answer', '')[:80] + "...")
    print_data("Response time", f"{standalone_data.get('response_time_ms', 0)}ms")
    
    standalone_model = standalone_data.get('model_name')
    standalone_dataset = standalone_data.get('model_dataset')
    
    # Verify it's using SMU
    if "SMU" in standalone_dataset and "Saint Mary" in standalone_dataset:
        print_success("✓ Standalone uses SMU checkpoint")
    else:
        print_error(f"✗ Standalone NOT using SMU! Dataset: {standalone_dataset}")
    
    # ========================================================================
    # TEST B: COMPARE MODE (via conversation API)
    # ========================================================================
    print_header("TEST B: COMPARE MODE VIA CONVERSATION API")
    print_info(f"Question: {test_question}")
    print_info("Endpoint: POST /conversations/{id}/messages with mode=compare")
    
    # Create conversation with compare mode
    r_conv = requests.post(
        f"{BASE}/conversations",
        headers=headers,
        json={"title": "Compare SMU Test", "mode": "compare"}
    )
    
    if r_conv.status_code != 201:
        print_error(f"Conversation creation failed: {r_conv.status_code} - {r_conv.text}")
        return
    
    conv_id = r_conv.json()["id"]
    print_info(f"Created conversation: {conv_id}")
    
    # Send message with compare mode
    r_compare = requests.post(
        f"{BASE}/conversations/{conv_id}/messages",
        headers=headers,
        json={"question": test_question, "mode": "compare"}
    )
    
    if r_compare.status_code != 200:
        print_error(f"Compare message failed: {r_compare.status_code} - {r_compare.text}")
        return
    
    compare_response = r_compare.json()["assistant_message"]
    compare_data = compare_response.get("data", {})
    
    print_success(f"Status: {r_compare.status_code}")
    print_data("Mode returned", compare_response.get('mode'))
    print_data("Comparison status", compare_data.get('comparison_status'))
    print_data("Has retrieval_result", bool(compare_data.get('retrieval_result')))
    print_data("Has generative_result", bool(compare_data.get('generative_result')))
    
    if not compare_data.get('generative_result'):
        print_error("✗ No generative result in Compare response!")
        return
    
    gen_result = compare_data['generative_result']
    
    print("\n" + Fore.CYAN + "Generative Result in Compare Mode:" + Style.RESET_ALL)
    print_data("Model name", gen_result.get('model_name'))
    print_data("Model dataset", gen_result.get('model_dataset', '')[:70] + "...")
    print_data("Answer preview", gen_result.get('answer', '')[:80] + "...")
    print_data("Response time", f"{gen_result.get('response_time_ms', 0)}ms")
    
    compare_model = gen_result.get('model_name')
    compare_dataset = gen_result.get('model_dataset')
    
    # Verify it's using SMU
    if "SMU" in compare_dataset and "Saint Mary" in compare_dataset:
        print_success("✓ Compare mode uses SMU checkpoint")
    else:
        print_error(f"✗ Compare mode NOT using SMU! Dataset: {compare_dataset}")
    
    # ========================================================================
    # COMPARISON: Both should match
    # ========================================================================
    print_header("CHECKPOINT VERIFICATION")
    
    print_info("Standalone Generative:")
    print_data("  Model", standalone_model)
    print_data("  Dataset", standalone_dataset)
    
    print_info("\nCompare Mode Generative:")
    print_data("  Model", compare_model)
    print_data("  Dataset", compare_dataset)
    
    # Check if they match
    model_match = standalone_model == compare_model
    dataset_match = standalone_dataset == compare_dataset
    
    print("\n" + Fore.CYAN + "Verification Results:" + Style.RESET_ALL)
    
    if model_match:
        print_success(f"✓ Model names match: {standalone_model}")
    else:
        print_error(f"✗ Model names DON'T match!")
        print_error(f"  Standalone: {standalone_model}")
        print_error(f"  Compare:    {compare_model}")
    
    if dataset_match:
        print_success(f"✓ Dataset names match: {standalone_dataset}")
    else:
        print_error(f"✗ Dataset names DON'T match!")
        print_error(f"  Standalone: {standalone_dataset}")
        print_error(f"  Compare:    {compare_dataset}")
    
    # Check for Cornell references
    has_cornell_standalone = "cornell" in standalone_dataset.lower()
    has_cornell_compare = "cornell" in compare_dataset.lower()
    
    if has_cornell_standalone or has_cornell_compare:
        print_error("✗ CORNELL REFERENCE FOUND!")
        if has_cornell_standalone:
            print_error("  Found in standalone generative")
        if has_cornell_compare:
            print_error("  Found in compare mode")
    else:
        print_success("✓ No Cornell references found")
    
    # Check for SMU references
    has_smu_standalone = "smu" in standalone_dataset.lower() and "saint mary" in standalone_dataset.lower()
    has_smu_compare = "smu" in compare_dataset.lower() and "saint mary" in compare_dataset.lower()
    
    if has_smu_standalone and has_smu_compare:
        print_success("✓ Both use SMU University FAQ Dataset")
    else:
        print_error("✗ SMU dataset not found in both!")
        if not has_smu_standalone:
            print_error("  Missing in standalone generative")
        if not has_smu_compare:
            print_error("  Missing in compare mode")
    
    # ========================================================================
    # FINAL VERDICT
    # ========================================================================
    print_header("FINAL VERDICT")
    
    all_pass = (
        model_match and 
        dataset_match and 
        not has_cornell_standalone and 
        not has_cornell_compare and
        has_smu_standalone and 
        has_smu_compare
    )
    
    if all_pass:
        print(f"{Fore.GREEN}{'='*80}")
        print(f"{Fore.GREEN}✓✓✓ ALL TESTS PASSED ✓✓✓")
        print(f"{Fore.GREEN}Compare mode correctly uses SMU FAQ fine-tuned checkpoint!")
        print(f"{Fore.GREEN}{'='*80}{Style.RESET_ALL}\n")
    else:
        print(f"{Fore.RED}{'='*80}")
        print(f"{Fore.RED}✗✗✗ TEST FAILED ✗✗✗")
        print(f"{Fore.RED}Compare mode is NOT using the SMU checkpoint correctly")
        print(f"{Fore.RED}{'='*80}{Style.RESET_ALL}\n")
    
    # ========================================================================
    # BONUS: Test retrieval in Compare mode still uses data.json
    # ========================================================================
    print_header("BONUS: VERIFY RETRIEVAL IN COMPARE MODE")
    
    if compare_data.get('retrieval_result'):
        ret_result = compare_data['retrieval_result']
        print_success("Retrieval result present in Compare mode")
        print_data("Answer preview", ret_result.get('answer', '')[:80] + "...")
        print_data("Confidence", f"{ret_result.get('confidence', 0) * 100:.1f}%")
        print_data("Source", ret_result.get('source'))
        
        if ret_result.get('matched_faq'):
            print_success("✓ FAQ matched from data.json (100-entry dataset)")
        else:
            print_info("No FAQ match (confidence below threshold)")
    else:
        print_error("✗ No retrieval result in Compare mode!")

if __name__ == "__main__":
    try:
        test_compare_uses_smu()
    except Exception as e:
        print_error(f"Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
