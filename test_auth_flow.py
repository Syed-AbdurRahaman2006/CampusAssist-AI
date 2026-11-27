"""Test authentication flow end-to-end."""
import requests
import time

BASE_URL = "http://localhost:8001"

def test_cors_preflight():
    """Test CORS preflight request."""
    print("Testing CORS preflight...")
    headers = {
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type",
    }
    response = requests.options(f"{BASE_URL}/auth/login", headers=headers)
    print(f"  OPTIONS /auth/login: {response.status_code}")
    if response.status_code == 200:
        print("  ✅ CORS preflight successful")
        print(f"  Allowed origins: {response.headers.get('access-control-allow-origin')}")
        print(f"  Allowed methods: {response.headers.get('access-control-allow-methods')}")
        print(f"  Allowed headers: {response.headers.get('access-control-allow-headers')}")
    else:
        print(f"  ❌ CORS preflight failed: {response.text}")
    return response.status_code == 200

def test_registration():
    """Test user registration."""
    print("\nTesting registration...")
    email = f"testuser_{int(time.time())}@example.com"
    headers = {
        "Content-Type": "application/json",
        "Origin": "http://localhost:5173",
    }
    data = {
        "email": email,
        "password": "securepass123",
        "full_name": "Test User"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=data, headers=headers)
    print(f"  POST /auth/register: {response.status_code}")
    
    if response.status_code == 201:
        print(f"  ✅ Registration successful")
        result = response.json()
        print(f"  Token received: {result['access_token'][:20]}...")
        return email, result['access_token']
    else:
        print(f"  ❌ Registration failed: {response.text}")
        return None, None

def test_login(email, password="securepass123"):
    """Test user login."""
    print("\nTesting login...")
    headers = {
        "Content-Type": "application/json",
        "Origin": "http://localhost:5173",
    }
    data = {
        "email": email,
        "password": password
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=data, headers=headers)
    print(f"  POST /auth/login: {response.status_code}")
    
    if response.status_code == 200:
        print(f"  ✅ Login successful")
        result = response.json()
        print(f"  Token received: {result['access_token'][:20]}...")
        return result['access_token']
    else:
        print(f"  ❌ Login failed: {response.text}")
        return None

def test_authenticated_request(token):
    """Test authenticated request."""
    print("\nTesting authenticated request...")
    headers = {
        "Authorization": f"Bearer {token}",
        "Origin": "http://localhost:5173",
    }
    
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print(f"  GET /auth/me: {response.status_code}")
    
    if response.status_code == 200:
        print(f"  ✅ Authenticated request successful")
        result = response.json()
        print(f"  User: {result['email']}")
        return True
    else:
        print(f"  ❌ Authenticated request failed: {response.text}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("Authentication Flow Test")
    print("=" * 60)
    
    # Test 1: CORS preflight
    if not test_cors_preflight():
        print("\n❌ CORS preflight failed. Stopping tests.")
        return
    
    # Test 2: Registration
    email, token = test_registration()
    if not email or not token:
        print("\n❌ Registration failed. Stopping tests.")
        return
    
    # Test 3: Login
    login_token = test_login(email)
    if not login_token:
        print("\n❌ Login failed. Stopping tests.")
        return
    
    # Test 4: Authenticated request
    if not test_authenticated_request(login_token):
        print("\n❌ Authenticated request failed.")
        return
    
    print("\n" + "=" * 60)
    print("✅ All tests passed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to backend server.")
        print("   Make sure the server is running on http://localhost:8001")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
