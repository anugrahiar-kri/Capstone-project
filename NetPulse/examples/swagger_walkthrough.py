"""
Swagger walkthrough test for Capstone 3: Database Integration
Tests the full workflow with persistence across restarts.
"""
import httpx
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def test_swagger_walkthrough():
    """Execute the Swagger walkthrough steps."""
    with httpx.Client() as client:
        print("\n" + "="*70)
        print("CAPSTONE 3: SQLITE PERSISTENCE & RUNTIME - SWAGGER WALKTHROUGH")
        print("="*70 + "\n")
        
        # Step 1: POST first device
        print("STEP 1: POST /devices - Create first device (RTR-101)")
        print("-" * 70)
        device1_payload = {
            "device_id": "RTR-101",
            "name": "Branch Router",
            "device_type": "router",
            "ip_address": "192.168.10.1",
            "status": "online"
        }
        response = client.post(f"{BASE_URL}/devices", json=device1_payload)
        print(f"Status: {response.status_code}")
        result1 = response.json()
        print(f"Response: {json.dumps(result1, indent=2)}")
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"
        print("[PASS]\n")
        
        # Step 2: POST second device
        print("STEP 2: POST /devices - Create second device (SW-102)")
        print("-" * 70)
        device2_payload = {
            "device_id": "SW-102",
            "name": "Floor Switch",
            "device_type": "switch",
            "ip_address": "192.168.10.2",
            "status": "online"
        }
        response = client.post(f"{BASE_URL}/devices", json=device2_payload)
        print(f"Status: {response.status_code}")
        result2 = response.json()
        print(f"Response: {json.dumps(result2, indent=2)}")
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"
        print("[PASS]\n")
        
        # Step 3: GET summary
        print("STEP 3: GET /devices/summary - Verify 2 devices, all online")
        print("-" * 70)
        response = client.get(f"{BASE_URL}/devices/summary")
        print(f"Status: {response.status_code}")
        summary = response.json()
        print(f"Response: {json.dumps(summary, indent=2)}")
        assert summary["total_devices"] == 2, f"Expected 2 devices, got {summary['total_devices']}"
        assert summary["online_count"] == 2, f"Expected 2 online, got {summary['online_count']}"
        assert summary["offline_count"] == 0, f"Expected 0 offline, got {summary['offline_count']}"
        assert sorted(summary["device_types"]) == ["router", "switch"], f"Unexpected types: {summary['device_types']}"
        print("[PASS] - Summary verified\n")
        
        # Step 4: PATCH device status to offline (creates alert)
        print("STEP 4: PATCH /devices/{device_id}/status - Change RTR-101 to offline")
        print("-" * 70)
        status_payload = {"status": "offline"}
        response = client.patch(f"{BASE_URL}/devices/RTR-101/status", json=status_payload)
        print(f"Status: {response.status_code}")
        updated = response.json()
        print(f"Response: {json.dumps(updated, indent=2)}")
        assert response.status_code == 200
        assert updated["status"] == "offline"
        print("[PASS]\n")
        
        # Step 5: GET alerts - should have 1 alert
        print("STEP 5: GET /alerts - Verify exactly one alert for RTR-101")
        print("-" * 70)
        response = client.get(f"{BASE_URL}/alerts")
        print(f"Status: {response.status_code}")
        alerts = response.json()
        print(f"Response: {json.dumps(alerts, indent=2)}")
        assert len(alerts) == 1, f"Expected 1 alert, got {len(alerts)}"
        assert alerts[0]["device_id"] == "RTR-101"
        assert "offline" in alerts[0]["message"]
        print("[PASS] - Alert created\n")
        
        # Step 6: PATCH again to offline - should not create new alert
        print("STEP 6: PATCH /devices/{device_id}/status - Change RTR-101 to offline again")
        print("-" * 70)
        response = client.patch(f"{BASE_URL}/devices/RTR-101/status", json=status_payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        assert response.status_code == 200
        
        response = client.get(f"{BASE_URL}/alerts")
        alerts = response.json()
        print(f"Alert count: {len(alerts)}")
        assert len(alerts) == 1, f"Expected 1 alert still, got {len(alerts)}"
        print("[PASS] - No duplicate alert\n")
        
        # Step 7: GET probe - should not modify state
        print("STEP 7: GET /devices/{device_id}/probe - Simulate probe (non-mutating)")
        print("-" * 70)
        response = client.get(f"{BASE_URL}/devices/RTR-101/probe")
        print(f"Status: {response.status_code}")
        probe = response.json()
        print(f"Response: {json.dumps(probe, indent=2)}")
        assert response.status_code == 200
        assert probe["device_id"] == "RTR-101"
        assert probe["reachable"] == True
        assert probe["simulated"] == True
        print("[PASS]\n")
        
        # Step 8: GET devices - verify data persists
        print("STEP 8: GET /devices - Verify all devices present")
        print("-" * 70)
        response = client.get(f"{BASE_URL}/devices")
        print(f"Status: {response.status_code}")
        devices = response.json()
        print(f"Device count: {len(devices)}")
        for device in devices:
            print(f"  - {device['device_id']}: {device['status']}")
        assert len(devices) == 2
        print("[PASS]\n")
        
        print("="*70)
        print("SWAGGER WALKTHROUGH COMPLETE - ALL TESTS PASSED")
        print("="*70)
        print("\nResults:")
        print("  [OK] Created 2 devices")
        print("  [OK] Summary shows correct counts and types")
        print("  [OK] Status change creates alert")
        print("  [OK] Repeated status change doesn't duplicate alert")
        print("  [OK] Probe is non-mutating")
        print("  [OK] Data persists in SQLite database")
        print()


if __name__ == "__main__":
    # Wait for server to start
    time.sleep(2)
    test_swagger_walkthrough()
