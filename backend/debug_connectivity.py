
import requests
import json
import uuid

BASE_URL = "http://localhost:8000/v1"

def test_connectivity():
    print("Testing Suna Backend Connectivity...")
    
    try:
        # 1. Health Check
        resp = requests.get(f"{BASE_URL}/health")
        print(f"Health Check (/health): {resp.status_code}")
        if resp.status_code == 200:
            print(f"   Response: {resp.json().get('status')}")
        
        # 2. Redis Check
        resp = requests.get(f"{BASE_URL}/debug/redis")
        print(f"Redis Check (/debug/redis): {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            print(f"   Status: {data.get('status')}")
            if data.get('status') != 'ok':
                print(f"   Error: {data.get('error')}")
        else:
            print(f"   Error: {resp.text}")

        print("\nNote: Baseline connectivity established. For full auth simulation, a valid JWT is required.")
        
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    test_connectivity()
