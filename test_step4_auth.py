"""Test Step 4: Authentication and Chat Persistence."""

import requests
import json
from datetime import datetime
import sys

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

API_URL = "http://127.0.0.1:8001"


def test_registration():
    """Test user registration."""
    print("\n1. Testing User Registration...")
    
    # Test with new user
    response = requests.post(f"{API_URL}/auth/register", json={
        "email": f"test_{datetime.now().timestamp()}@example.com",
        "password": "testpass123",
        "full_name": "Test User"
    })
    
    if response.status_code == 201:
        data = response.json()
        print(f"   ✅ Registration successful: {data['email']}")
        return data['email']
    else:
        print(f"   ❌ Registration failed: {response.json()}")
        return None


def test_login(email):
    """Test user login."""
    print("\n2. Testing User Login...")
    
    response = requests.post(f"{API_URL}/auth/login", json={
        "email": email,
        "password": "testpass123"
    })
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Login successful")
        print(f"   Token: {data['access_token'][:30]}...")
        return data['access_token']
    else:
        print(f"   ❌ Login failed: {response.json()}")
        return None


def test_invalid_login():
    """Test invalid login."""
    print("\n3. Testing Invalid Login...")
    
    response = requests.post(f"{API_URL}/auth/login", json={
        "email": "wrong@example.com",
        "password": "wrongpass"
    })
    
    if response.status_code == 401:
        print("   ✅ Correctly rejected invalid credentials")
        return True
    else:
        print(f"   ❌ Should have rejected: {response.status_code}")
        return False


def test_get_me(token):
    """Test get current user."""
    print("\n4. Testing Get Current User...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_URL}/auth/me", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Retrieved user: {data['email']}")
        return True
    else:
        print(f"   ❌ Failed: {response.json()}")
        return False


def test_protected_route_without_auth():
    """Test accessing protected route without authentication."""
    print("\n5. Testing Protected Route Without Auth...")
    
    response = requests.get(f"{API_URL}/conversations")
    
    if response.status_code == 401 or response.status_code == 403:
        print("   ✅ Correctly blocked unauthorized access")
        return True
    else:
        print(f"   ❌ Should have blocked access: {response.status_code}")
        return False


def test_create_conversation(token):
    """Test creating a conversation."""
    print("\n6. Testing Create Conversation...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{API_URL}/conversations", 
        headers=headers,
        json={"title": "Test Conversation", "mode": "retrieval"}
    )
    
    if response.status_code == 201:
        data = response.json()
        print(f"   ✅ Conversation created: {data['id']}")
        return data['id']
    else:
        print(f"   ❌ Failed: {response.json()}")
        return None


def test_send_message(token, conv_id):
    """Test sending a message in conversation."""
    print("\n7. Testing Send Message (Retrieval Mode)...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{API_URL}/conversations/{conv_id}/messages",
        headers=headers,
        json={"question": "What are the library timings?"}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Message sent and response received")
        print(f"   User: {data['user_message']['content'][:50]}")
        print(f"   Assistant: {data['assistant_message']['data']['answer'][:50]}...")
        return True
    else:
        print(f"   ❌ Failed: {response.json()}")
        return False


def test_get_conversations(token):
    """Test getting all conversations."""
    print("\n8. Testing Get All Conversations...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_URL}/conversations", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Retrieved {len(data)} conversation(s)")
        for conv in data:
            print(f"      - {conv['title']} ({conv['message_count']} messages)")
        return True
    else:
        print(f"   ❌ Failed: {response.json()}")
        return False


def test_get_conversation_detail(token, conv_id):
    """Test getting conversation with messages."""
    print("\n9. Testing Get Conversation Detail...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_URL}/conversations/{conv_id}", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Retrieved conversation: {data['title']}")
        print(f"   Messages: {len(data['messages'])}")
        return True
    else:
        print(f"   ❌ Failed: {response.json()}")
        return False


def test_generative_mode(token):
    """Test generative mode in conversation."""
    print("\n10. Testing Generative Mode...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create conversation with generative mode
    response = requests.post(f"{API_URL}/conversations",
        headers=headers,
        json={"title": "AI Chat Test", "mode": "generative"}
    )
    
    if response.status_code != 201:
        print(f"   ❌ Failed to create conversation: {response.json()}")
        return False
    
    conv_id = response.json()['id']
    
    # Send message
    response = requests.post(
        f"{API_URL}/conversations/{conv_id}/messages",
        headers=headers,
        json={"question": "Hello, how are you?"}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Generative response received")
        print(f"   Answer: {data['assistant_message']['data']['answer'][:60]}...")
        return True
    else:
        print(f"   ❌ Failed: {response.json()}")
        return False


def test_compare_mode(token):
    """Test compare mode in conversation."""
    print("\n11. Testing Compare Mode...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create conversation with compare mode
    response = requests.post(f"{API_URL}/conversations",
        headers=headers,
        json={"title": "Compare Test", "mode": "compare"}
    )
    
    if response.status_code != 201:
        print(f"   ❌ Failed to create conversation: {response.json()}")
        return False
    
    conv_id = response.json()['id']
    
    # Send message
    response = requests.post(
        f"{API_URL}/conversations/{conv_id}/messages",
        headers=headers,
        json={"question": "What are the library timings?"}
    )
    
    if response.status_code == 200:
        data = response.json()
        result = data['assistant_message']['data']
        print(f"   ✅ Compare response received")
        print(f"   Status: {result['comparison_status']}")
        print(f"   Retrieval: {result['retrieval_result']['answer'][:40]}...")
        print(f"   Generative: {result['generative_result']['answer'][:40]}...")
        return True
    else:
        print(f"   ❌ Failed: {response.json()}")
        return False


def test_delete_conversation(token, conv_id):
    """Test deleting a conversation."""
    print("\n12. Testing Delete Conversation...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(f"{API_URL}/conversations/{conv_id}", headers=headers)
    
    if response.status_code == 204:
        print("   ✅ Conversation deleted successfully")
        return True
    else:
        print(f"   ❌ Failed: {response.status_code}")
        return False


def test_user_isolation(token1):
    """Test that users can only access their own conversations."""
    print("\n13. Testing User Isolation...")
    
    # Create conversation with user 1
    headers1 = {"Authorization": f"Bearer {token1}"}
    response = requests.post(f"{API_URL}/conversations",
        headers=headers1,
        json={"title": "User 1 Conversation", "mode": "retrieval"}
    )
    conv_id = response.json()['id']
    
    # Create user 2
    email2 = f"test2_{datetime.now().timestamp()}@example.com"
    requests.post(f"{API_URL}/auth/register", json={
        "email": email2,
        "password": "testpass123"
    })
    
    response = requests.post(f"{API_URL}/auth/login", json={
        "email": email2,
        "password": "testpass123"
    })
    token2 = response.json()['access_token']
    
    # Try to access user 1's conversation with user 2's token
    headers2 = {"Authorization": f"Bearer {token2}"}
    response = requests.get(f"{API_URL}/conversations/{conv_id}", headers=headers2)
    
    if response.status_code == 404:
        print("   ✅ User 2 cannot access User 1's conversation")
        return True
    else:
        print(f"   ❌ Security issue: User 2 accessed User 1's data")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Step 4: Authentication & Chat Persistence Tests")
    print("=" * 60)
    
    results = []
    
    # Test registration and login
    email = test_registration()
    if not email:
        print("\n❌ Registration failed, cannot continue tests")
        return
    
    token = test_login(email)
    if not token:
        print("\n❌ Login failed, cannot continue tests")
        return
    
    results.append(("Registration", True))
    results.append(("Login", True))
    results.append(("Invalid Login", test_invalid_login()))
    results.append(("Get Current User", test_get_me(token)))
    results.append(("Protected Route Block", test_protected_route_without_auth()))
    
    # Test conversations
    conv_id = test_create_conversation(token)
    if conv_id:
        results.append(("Create Conversation", True))
        results.append(("Send Message", test_send_message(token, conv_id)))
        results.append(("Get Conversations", test_get_conversations(token)))
        results.append(("Get Conversation Detail", test_get_conversation_detail(token, conv_id)))
    else:
        results.append(("Create Conversation", False))
    
    # Test all three modes
    results.append(("Generative Mode", test_generative_mode(token)))
    results.append(("Compare Mode", test_compare_mode(token)))
    
    # Test deletion and security
    if conv_id:
        results.append(("Delete Conversation", test_delete_conversation(token, conv_id)))
    
    results.append(("User Isolation", test_user_isolation(token)))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")


if __name__ == "__main__":
    main()
