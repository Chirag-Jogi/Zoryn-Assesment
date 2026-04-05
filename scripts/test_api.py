import asyncio
import httpx
import json

BASE_URL = "http://127.0.0.1:8010"

async def test_edge_cases():
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=10.0) as client:
        print("\n--- Starting Edge Case Testing ---\n")

        # 1. Duplicate Registration
        print("[Test 1] Duplicate Registration")
        reg_data = {
            "email": "admin@example.com",
            "password": "newpassword123",
            "full_name": "New Admin",
            "role": "admin"
        }
        resp = await client.post("/auth/register", json=reg_data)
        if resp.status_code == 400:
            print("[PASS] Correctly blocked duplicate registration (400).")
        else:
            print(f"[FAIL] Status code {resp.status_code}. Expected 400.")

        # 2. Invalid Login
        print("\n[Test 2] Invalid Login")
        login_data = {"username": "admin@example.com", "password": "wrongpassword"}
        resp = await client.post("/auth/login", data=login_data)
        if resp.status_code == 401:
            print("[PASS] Correctly blocked invalid login (401).")
        else:
            print(f"[FAIL] Status code {resp.status_code}. Expected 401.")

        # 3. Authentic Login (Get Tokens)
        print("\n[Test 3] Admin Login")
        login_data = {"username": "admin@example.com", "password": "password123"}
        resp = await client.post("/auth/login", data=login_data)
        admin_token = resp.json()["access_token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        print("[PASS] Admin logged in successfully.")

        # 4. Unauthorized Access (No Token)
        print("\n[Test 4] Unauthorized Access (No Token)")
        resp = await client.get("/records/")
        if resp.status_code == 401:
            print("[PASS] Blocked access without token (401).")
        else:
            print(f"[FAIL] Status code {resp.status_code}. Expected 401.")

        # 5. Viewer Role Limitation (RBAC)
        print("\n[Test 5] Viewer Role Restriction")
        # Login as viewer
        resp = await client.post("/auth/login", data={"username": "viewer@example.com", "password": "password123"})
        viewer_token = resp.json()["access_token"]
        viewer_headers = {"Authorization": f"Bearer {viewer_token}"}
        
        # Viewer trying to POST a record
        new_record = {
            "amount": 100.0,
            "type": "expense",
            "category": "Testing",
            "description": "Exploit attempt",
            "date": "2024-04-05T12:00:00"
        }
        resp = await client.post("/records/", json=new_record, headers=viewer_headers)
        if resp.status_code == 403:
            print("[PASS] Correctly blocked Viewer from creating record (403).")
        else:
            print(f"[FAIL] Status code {resp.status_code}. Expected 403.")

        # 6. Admin Create & Filter Check
        print("\n[Test 6] Admin Create & Date Filtering")
        resp = await client.post("/records/", json=new_record, headers=admin_headers)
        if resp.status_code == 200:
            print("[PASS] Admin created record successfully.")
        
        # Test Filter
        resp = await client.get("/records/", params={"category": "Testing"}, headers=admin_headers)
        records = resp.json()
        if len(records) >= 1 and records[0]["category"] == "Testing":
            print("[PASS] Filtering by category works.")
        else:
            print("[FAIL] Filtering did not find the newly created record.")

        # 7. Dashboard Consistency
        print("\n[Test 7] Dashboard Summary")
        resp = await client.get("/dashboard/summary", headers=admin_headers)
        if resp.status_code == 200 and "total_income" in resp.json():
            summary = resp.json()
            print(f"[PASS] Dashboard summary active. (Net Balance: {summary['net_balance']})")
        else:
            print("[FAIL] Dashboard summary unreachable or invalid.")

        print("\n--- Edge Case Testing Complete ---\n")

if __name__ == "__main__":
    try:
        asyncio.run(test_edge_cases())
    except Exception as e:
        print(f"Error during testing: {e}")
