# core/tests/manual_tests.py
"""
Simple test runner for ByteSmile modules.
No pytest, no complex fixtures.
"""

import requests
import json
import os
import random

BASE_URL = os.getenv("MY_DOMAIN", "http://localhost:8100")

print(f"🧪 Running tests against {BASE_URL}...")
def test_register():
    print("🧪 Testing user registration...")
    payload = {
        "username": "test_user",
        "password": "test123",
        "role": "admin"
    }
    res = requests.post(f"{BASE_URL}/api/auth/register", json=payload)
    print("Status:", res.status_code)
    print("Response:", res.text)

def test_login():
    print("🧪 Testing login...")
    payload = {
        "username": "admin",
        "password": "admin"
    }
    res = requests.post(f"{BASE_URL}/api/auth/login", json=payload)
    print("Status:", res.status_code)
    try:
        token = res.json().get("access_token")
        print("[PASSED] Access Token:", token[:30] + "..." if token else "[FAILED] ❌ No token")
        return token
    except:
        print("[FAILED] ❌ Login failed:", res.text)
        return None

def test_invite_create(token):
    print("🧪 Testing invite creation...")
    random_username = "test_user_" + str(random.randint(1000, 9999))
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": f"{random_username}@example.com",
        "role": "dentist"
    }
    res = requests.post(f"{BASE_URL}/api/invite/create", headers=headers, json=payload)
    print("Status:", res.status_code)
    print("Response:", res.text)
    token = res.json().get("invite_link").split("token=")[1]
    print("Invite Token:", token[:30])
    return token

def test_invite_verify(token):
    print("🧪 Verifying latest invite...")
    # Fetch the invite manually from API or DB if available
    res = requests.get(f"{BASE_URL}/api/invite/verify?token={token}")
    print("Status:", res.status_code)
    print("Response:", res.text)


def flow_test_invite():
    print("__________ 🧪 Testing invite flow __________")
    token = test_login()
    if token:
        invite_token = test_invite_create(token)
        test_invite_verify(invite_token)
    else:
        return "❌ Login failed.", None


if __name__ == "__main__":
    print("🚀 ByteSmile Manual Tests Starting...\n")
    test_login()
    
    flow_test_invite()
    print("\n✅ Tests completed.")
