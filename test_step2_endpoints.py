"""
Step 2: Backend Endpoint Testing Script
Tests the three separate chat pipelines: retrieval, generative, and comparison.
"""

import requests
import json
from datetime import datetime
from typing import Dict, Any

# API base URL
API_BASE = "http://localhost:8000"


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"{title}")
    print("=" * 80)


def print_result(test_name: str, success: bool, details: str = ""):
    """Print test result."""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {test_name}")
    if details:
        print(f"   {details}")


def test_health_endpoint() -> bool:
    """Test health endpoint."""
    print_section("1. Testing Health Endpoint")
    
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Status: {data.get('status')}")
            print(f"   Version: {data.get('version')}")
            print_result("Health endpoint", True)
            return True
        else:
            print_result("Health endpoint", False, f"Status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_result("Health endpoint", False, f"Error: {e}")
        return False


def test_model_status_endpoint() -> Dict[str, Any]:
    """Test model status endpoint and return status info."""
    print_section("2. Testing Model Status Endpoint")
    
    try:
        response = requests.get(f"{API_BASE}/models/status", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Backend status: {data.get('backend_status')}")
            print(f"   Retrieval available: {data.get('retrieval_available')}")
            print(f"   Generative available: {data.get('generative_available')}")
            print(f"   Generative loaded: {data.get('generative_model_loaded')}")
            print(f"   Model name: {data.get('generative_model_name')}")
            print(f"   FAQ count: {data.get('faq_count')}")
            print_result("Model status endpoint", True)
            return data
        else:
            print_result("Model status endpoint", False, f"Status code: {response.status_code}")
            return {}
            
    except Exception as e:
        print_result("Model status endpoint", False, f"Error: {e}")
        return {}


def test_retrieval_endpoint() -> bool:
    """Test retrieval endpoint with actual campus question."""
    print_section("3. Testing Retrieval Endpoint (/chat/retrieval)")
    
    test_cases = [
        {
            "question": "What are the library timings?",
            "expect_match": True,
            "description": "Should match FAQ about library hours"
        },
        {
            "question": "How do I apply for hostel?",
            "expect_match": True,
            "description": "Should match FAQ about hostel application"
        },
        {
            "question": "Tell me about quantum physics",
            "expect_match": False,
            "description": "Should NOT match any FAQ (non-campus topic)"
        }
    ]
    
    all_passed = True
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n   Test {i}: {test['description']}")
        print(f"   Question: \"{test['question']}\"")
        
        try:
            response = requests.post(
                f"{API_BASE}/chat/retrieval",
                json={"question": test["question"]},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                assert "question" in data, "Missing 'question' field"
                assert "answer" in data, "Missing 'answer' field"
                assert "mode" in data, "Missing 'mode' field"
                assert "confidence" in data, "Missing 'confidence' field"
                assert "response_time_ms" in data, "Missing 'response_time_ms' field"
                
                # Validate mode
                assert data["mode"] == "retrieval", f"Wrong mode: {data['mode']}"
                
                # Print results
                print(f"   Answer: \"{data['answer'][:100]}...\"")
                print(f"   Matched FAQ: {data.get('matched_faq', 'None')}")
                print(f"   Confidence: {data['confidence']:.2%}")
                print(f"   Response time: {data['response_time_ms']}ms")
                
                # Check expectations
                if test["expect_match"]:
                    if data["confidence"] >= 0.45:
                        print_result(f"Test {i}", True, "FAQ match found as expected")
                    else:
                        print_result(f"Test {i}", False, "Expected FAQ match but confidence too low")
                        all_passed = False
                else:
                    if data["confidence"] < 0.45:
                        print_result(f"Test {i}", True, "No match as expected")
                    else:
                        print_result(f"Test {i}", False, "Expected no match but got one")
                        all_passed = False
                        
            else:
                print_result(f"Test {i}", False, f"Status code: {response.status_code}")
                all_passed = False
                
        except AssertionError as e:
            print_result(f"Test {i}", False, f"Validation error: {e}")
            all_passed = False
        except Exception as e:
            print_result(f"Test {i}", False, f"Error: {e}")
            all_passed = False
    
    return all_passed


def test_generative_endpoint() -> bool:
    """Test generative endpoint with actual text generation."""
    print_section("4. Testing Generative Endpoint (/chat/generative)")
    
    test_cases = [
        "Hello, how are you?",
        "What makes a good student?",
        "Tell me about college life.",
    ]
    
    all_passed = True
    
    for i, question in enumerate(test_cases, 1):
        print(f"\n   Test {i}: \"{question}\"")
        
        try:
            response = requests.post(
                f"{API_BASE}/chat/generative",
                json={"question": question},
                timeout=30  # Longer timeout for model generation
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                assert "question" in data, "Missing 'question' field"
                assert "answer" in data, "Missing 'answer' field"
                assert "mode" in data, "Missing 'mode' field"
                assert "model_name" in data, "Missing 'model_name' field"
                assert "model_dataset" in data, "Missing 'model_dataset' field"
                assert "disclaimer" in data, "Missing 'disclaimer' field"
                assert "response_time_ms" in data, "Missing 'response_time_ms' field"
                
                # Validate mode
                assert data["mode"] == "generative", f"Wrong mode: {data['mode']}"
                
                # Validate answer is not empty
                assert data["answer"], "Answer is empty"
                assert len(data["answer"]) > 5, "Answer too short"
                
                # Print results
                print(f"   Answer: \"{data['answer']}\"")
                print(f"   Model: {data['model_name']}")
                print(f"   Dataset: {data['model_dataset']}")
                print(f"   Response time: {data['response_time_ms']}ms")
                print(f"   Disclaimer: {data['disclaimer'][:50]}...")
                
                # Check that answer is different from question (not just echoing)
                if data["answer"].lower() != question.lower():
                    print_result(f"Test {i}", True, "Generated valid response")
                else:
                    print_result(f"Test {i}", False, "Answer is identical to question")
                    all_passed = False
                    
            elif response.status_code == 503:
                # Model not loaded (expected if dependencies missing)
                data = response.json()
                print(f"   Model unavailable: {data.get('detail')}")
                print_result(f"Test {i}", False, "Model not loaded (may need torch/transformers)")
                all_passed = False
            else:
                print_result(f"Test {i}", False, f"Status code: {response.status_code}")
                all_passed = False
                
        except AssertionError as e:
            print_result(f"Test {i}", False, f"Validation error: {e}")
            all_passed = False
        except Exception as e:
            print_result(f"Test {i}", False, f"Error: {e}")
            all_passed = False
    
    return all_passed


def test_comparison_endpoint() -> bool:
    """Test comparison endpoint returns both results."""
    print_section("5. Testing Comparison Endpoint (/chat/compare)")
    
    question = "What are the library timings?"
    
    print(f"\n   Question: \"{question}\"")
    
    try:
        response = requests.post(
            f"{API_BASE}/chat/compare",
            json={"question": question},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Validate response structure
            assert "question" in data, "Missing 'question' field"
            assert "retrieval_result" in data, "Missing 'retrieval_result' field"
            assert "generative_result" in data, "Missing 'generative_result' field"
            assert "comparison_status" in data, "Missing 'comparison_status' field"
            assert "total_response_time_ms" in data, "Missing 'total_response_time_ms' field"
            
            print(f"\n   Comparison Status: {data['comparison_status']}")
            print(f"   Total Response Time: {data['total_response_time_ms']}ms")
            
            # Print retrieval result
            if data["retrieval_result"]:
                r = data["retrieval_result"]
                print(f"\n   RETRIEVAL RESULT:")
                print(f"   - Answer: \"{r['answer'][:80]}...\"")
                print(f"   - Confidence: {r['confidence']:.2%}")
                print(f"   - Response time: {r['response_time_ms']}ms")
            else:
                print(f"\n   RETRIEVAL RESULT: Failed")
            
            # Print generative result
            if data["generative_result"]:
                g = data["generative_result"]
                print(f"\n   GENERATIVE RESULT:")
                print(f"   - Answer: \"{g['answer'][:80]}...\"")
                print(f"   - Model: {g['model_name']}")
                print(f"   - Response time: {g['response_time_ms']}ms")
            else:
                print(f"\n   GENERATIVE RESULT: Failed or model not loaded")
            
            # Validate that if both succeeded, answers are different
            if data["retrieval_result"] and data["generative_result"]:
                r_answer = data["retrieval_result"]["answer"]
                g_answer = data["generative_result"]["answer"]
                
                if r_answer != g_answer:
                    print_result("Comparison endpoint", True, "Both pipelines executed independently")
                    return True
                else:
                    print_result("Comparison endpoint", False, "Answers are identical (possible substitution)")
                    return False
            elif data["retrieval_result"]:
                print_result("Comparison endpoint", True, "Retrieval succeeded (generative unavailable)")
                return True
            else:
                print_result("Comparison endpoint", False, "Both pipelines failed")
                return False
                
        else:
            print_result("Comparison endpoint", False, f"Status code: {response.status_code}")
            return False
            
    except AssertionError as e:
        print_result("Comparison endpoint", False, f"Validation error: {e}")
        return False
    except Exception as e:
        print_result("Comparison endpoint", False, f"Error: {e}")
        return False


def test_empty_question_validation() -> bool:
    """Test that empty questions are rejected."""
    print_section("6. Testing Empty Question Validation")
    
    test_cases = [
        {"question": ""},
        {"question": "   "},
        {"question": "\n\t"},
    ]
    
    endpoints = [
        "/chat/retrieval",
        "/chat/generative",
        "/chat/compare"
    ]
    
    all_passed = True
    
    for endpoint in endpoints:
        print(f"\n   Testing {endpoint}")
        
        for i, payload in enumerate(test_cases, 1):
            try:
                response = requests.post(
                    f"{API_BASE}{endpoint}",
                    json=payload,
                    timeout=5
                )
                
                # Should return 422 Unprocessable Entity for validation error
                if response.status_code == 422:
                    print_result(f"Empty validation {i}", True, "Rejected as expected")
                else:
                    print_result(f"Empty validation {i}", False, f"Accepted empty question (status: {response.status_code})")
                    all_passed = False
                    
            except Exception as e:
                print_result(f"Empty validation {i}", False, f"Error: {e}")
                all_passed = False
    
    return all_passed


def run_all_tests():
    """Run all endpoint tests."""
    print("=" * 80)
    print("STEP 2: BACKEND ENDPOINT TESTING")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Check if server is running
    try:
        requests.get(API_BASE, timeout=2)
    except:
        print(f"\n❌ ERROR: Backend server not running at {API_BASE}")
        print("   Start the server with: uvicorn main:app --reload")
        return
    
    results = []
    
    # Run tests
    results.append(("Health Endpoint", test_health_endpoint()))
    
    model_status = test_model_status_endpoint()
    results.append(("Model Status", bool(model_status)))
    
    results.append(("Retrieval Endpoint", test_retrieval_endpoint()))
    results.append(("Generative Endpoint", test_generative_endpoint()))
    results.append(("Comparison Endpoint", test_comparison_endpoint()))
    results.append(("Empty Question Validation", test_empty_question_validation()))
    
    # Summary
    print_section("TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\nResults: {passed}/{total} tests passed")
    print()
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "=" * 80)
    print(f"Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Save results
    with open("step2_test_results.json", "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "total_tests": total,
            "passed": passed,
            "failed": total - passed,
            "results": [{"test": name, "passed": result} for name, result in results]
        }, f, indent=2)
    
    print(f"\n✅ Results saved to: step2_test_results.json")


if __name__ == "__main__":
    run_all_tests()
