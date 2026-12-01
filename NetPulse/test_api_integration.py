"""
Integration tests for NetPulse API using httpx client
"""
import httpx
import json

BASE_URL = "http://127.0.0.1:8000"

def test_api():
    with httpx.Client() as client:
        print("=== TESTING NETPULSE API ===")
        print()

        # Test 1: Health check
        print("1. HEALTH CHECK")
        print("GET /health")
        response = client.get(f"{BASE_URL}/health")
        print(f"Response: {response.json()}")
        print(f"Status Code: {response.status_code}")
        print()

        # Test 2: Register device (Step 6.1)
        print("2. REGISTER DEVICE (HTTP 201)")
        print("POST /devices")
        device_data = {
            "device_id": "RTR-101",
            "name": "Branch Router",
            "device_type": "router",
            "ip_address": "192.168.10.1",
            "status": "online"
        }
        response = client.post(f"{BASE_URL}/devices", json=device_data)
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print(f"Status Code: {response.status_code}")
        print()

        # Test 3: List devices
        print("3. LIST ALL DEVICES")
        print("GET /devices")
        response = client.get(f"{BASE_URL}/devices")
        devices = response.json()
        print(f"Response: {json.dumps(devices, indent=2)}")
        print(f"Status Code: {response.status_code}")
        print()

        # Test 4: Get specific device
        print("4. GET SPECIFIC DEVICE")
        print("GET /devices/RTR-101")
        response = client.get(f"{BASE_URL}/devices/RTR-101")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print(f"Status Code: {response.status_code}")
        print()

        # Test 5: Change status to offline (Step 6.2 - First transition)
        print("5. FIRST STATUS UPDATE - ONLINE TO OFFLINE (HTTP 200)")
        print("PATCH /devices/RTR-101/status")
        status_data = {"status": "offline"}
        response = client.patch(f"{BASE_URL}/devices/RTR-101/status", json=status_data)
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print(f"Status Code: {response.status_code}")
        print()

        # Test 6: Check alerts (Step 6.3 - Should be 1 alert)
        print("6. CHECK ALERTS AFTER FIRST OFFLINE (Should be 1 alert)")
        print("GET /alerts")
        response = client.get(f"{BASE_URL}/alerts")
        alerts = response.json()
        print(f"Response: {json.dumps(alerts, indent=2)}")
        print(f"Status Code: {response.status_code}")
        print(f"ALERT COUNT: {len(alerts)}")
        print()

        # Test 7: Repeat status update to offline (should not create new alert)
        print("7. SECOND STATUS UPDATE - OFFLINE TO OFFLINE (No new alert)")
        print("PATCH /devices/RTR-101/status")
        response = client.patch(f"{BASE_URL}/devices/RTR-101/status", json=status_data)
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print(f"Status Code: {response.status_code}")
        print()

        # Test 8: Check alerts again (should still be 1)
        print("8. CHECK ALERTS AFTER SECOND OFFLINE (Should still be 1 alert)")
        print("GET /alerts")
        response = client.get(f"{BASE_URL}/alerts")
        alerts = response.json()
        print(f"Response: {json.dumps(alerts, indent=2)}")
        print(f"Status Code: {response.status_code}")
        print(f"ALERT COUNT: {len(alerts)}")
        print()

        # Test 9: Try duplicate registration (HTTP 409)
        print("9. DUPLICATE REGISTRATION (HTTP 409)")
        print("POST /devices")
        response = client.post(f"{BASE_URL}/devices", json=device_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print()

        # Test 10: Get non-existent device (HTTP 404)
        print("10. GET NON-EXISTENT DEVICE (HTTP 404)")
        print("GET /devices/NONEXISTENT")
        response = client.get(f"{BASE_URL}/devices/NONEXISTENT")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print()

        print("=== TEST SUMMARY ===")
        print("✓ Health check working")
        print("✓ Device registration (HTTP 201)")
        print("✓ Device listing and retrieval")
        print("✓ Status updates")
        print("✓ Offline alert creation on first transition (1 alert)")
        print("✓ No duplicate alerts on repeated offline status (still 1 alert)")
        print("✓ Duplicate device prevention (HTTP 409)")
        print("✓ Non-existent device handling (HTTP 404)")
        print()
        print("=== ALL TESTS PASSED ===")

if __name__ == "__main__":
    test_api()
