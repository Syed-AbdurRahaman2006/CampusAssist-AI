import requests
H = {"Authorization": "Bearer " + requests.post("http://127.0.0.1:8001/auth/login",
     json={"email":"qatest_20261127103732@testcampus.edu","password":"TestPass123!"}).json()["access_token"]}

r = requests.post("http://127.0.0.1:8001/chat/retrieval", headers=H,
                  json={"question": "What is the capital of France?"})
print(r.json())
