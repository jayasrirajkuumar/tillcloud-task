import requests
import json
import uuid

BASE_URL = "http://localhost:5000"

def test_security():
    print("--- Starting Security Verification ---")
    
    # 1. Register Store A
    store_a_data = {
        "name": "Store A",
        "location": "NY",
        "owner_email": f"a_{uuid.uuid4().hex[:6]}@test.com",
        "password": "password123"
    }
    resp_a = requests.post(f"{BASE_URL}/api/auth/register", json=store_a_data)
    if resp_a.status_code != 201:
        print(f"Failed to register Store A: {resp_a.text}")
        return
    
    data_a = resp_a.json()["data"]
    token_a = data_a["token"]
    id_a = data_a["store"]["id"]
    print(f"Registered Store A: {id_a}")

    # 2. Register Store B
    store_b_data = {
        "name": "Store B",
        "location": "LA",
        "owner_email": f"b_{uuid.uuid4().hex[:6]}@test.com",
        "password": "password123"
    }
    resp_b = requests.post(f"{BASE_URL}/api/auth/register", json=store_b_data)
    if resp_b.status_code != 201:
        print(f"Failed to register Store B: {resp_b.text}")
        return
    
    data_b = resp_b.json()["data"]
    id_b = data_b["store"]["id"]
    print(f"Registered Store B: {id_b}")

    headers_a = {"Authorization": f"Bearer {token_a}"}

    # 3. Try to access Store B's menu using Store A's token
    print(f"Attempting to access Store B's menu using Store A's token...")
    resp_bad = requests.get(f"{BASE_URL}/api/stores/{id_b}/menu", headers=headers_a)
    print(f"Response Status: {resp_bad.status_code}")
    print(f"Response Body: {resp_bad.json()}")
    
    if resp_bad.status_code == 403:
        print("✅ SUCCESS: Access forbidden (403) as expected.")
    else:
        print(f"❌ FAILURE: Expected 403, got {resp_bad.status_code}")

    # 4. Try to access Store A's menu using Store A's token
    print(f"Attempting to access Store A's menu using Store A's token...")
    resp_good = requests.get(f"{BASE_URL}/api/stores/{id_a}/menu", headers=headers_a)
    print(f"Response Status: {resp_good.status_code}")
    
    if resp_good.status_code == 200:
        print("✅ SUCCESS: Access allowed (200) for own store.")
    else:
        print(f"❌ FAILURE: Expected 200, got {resp_good.status_code}")

    print("--- Security Verification Complete ---")

if __name__ == "__main__":
    try:
        test_security()
    except Exception as e:
        print(f"Error running test: {e}")
        print("Make sure the server is running on http://localhost:5000")
