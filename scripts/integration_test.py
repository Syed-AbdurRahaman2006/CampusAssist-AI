'''Integration test for CampusAssist AI backend'''
import sys, uuid
sys.path.append(r'd:\\Projects\\CampusAssistAI')
from fastapi.testclient import TestClient
from main import app

def run():
    client = TestClient(app)
    # Register user
    email = f'test_{uuid.uuid4().hex[:6]}@example.com'
    password = 'StrongPass123!'
    r = client.post('/auth/register', json={'email': email, 'password': password})
    print('Register', r.status_code, r.json())
    # Login
    r = client.post('/auth/login', json={'email': email, 'password': password})
    print('Login', r.status_code, r.json())
    token = r.json().get('access_token')
    hdr = {'Authorization': f'Bearer {token}'}
    # Create conversation
    r = client.post('/conversations', json={'title': 'Test Conv'}, headers=hdr)
    print('Create conv', r.status_code, r.json())
    conv_id = r.json()['id']
    # Retrieval mode
    r = client.post(f'/chat/message/{conv_id}', json={'question': 'How do I apply for admission?', 'mode': 'retrieval'}, headers=hdr)
    print('Retrieval msg', r.status_code, r.json())
    # Generative mode
    r = client.post(f'/chat/message/{conv_id}', json={'question': 'Tell me a joke about programming.', 'mode': 'generative'}, headers=hdr)
    print('Generative msg', r.status_code, r.json())
    # Compare mode
    r = client.post(f'/chat/message/{conv_id}', json={'question': 'What are the library timings?', 'mode': 'compare'}, headers=hdr)
    print('Compare msg', r.status_code, r.json())
    # RAG mode
    r = client.post(f'/chat/message/{conv_id}', json={'question': 'Explain scholarship eligibility.', 'mode': 'rag'}, headers=hdr)
    print('RAG msg', r.status_code, r.json())
    # Unrelated retrieval
    r = client.post(f'/chat/message/{conv_id}', json={'question': 'What is the weather in Tokyo?', 'mode': 'retrieval'}, headers=hdr)
    print('Unrelated retrieval', r.status_code, r.json())
    # History count
    r = client.get(f'/chat/history/{conv_id}', headers=hdr)
    print('History count', r.status_code, len(r.json()))

if __name__ == '__main__':
    run()
