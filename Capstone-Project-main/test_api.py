import httpx
import json
import time

# Wait for server to be ready
time.sleep(2)

# Test the analytics endpoint
print("Testing GET /analytics/devices endpoint...\n")

try:
    response = httpx.get('http://127.0.0.1:8000/analytics/devices', timeout=5)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("\nAnalytics Response:")
        print(json.dumps(data, indent=2, default=str))
        
        print("\n✓ Analytics endpoint working!")
        
        # Verify key fields
        assert 'total_devices' in data, "Missing total_devices"
        assert 'online_count' in data, "Missing online_count"
        assert 'offline_count' in data, "Missing offline_count"
        assert 'devices_by_type' in data, "Missing devices_by_type"
        assert 'total_alerts' in data, "Missing total_alerts"
        assert 'repeated_alert_devices' in data, "Missing repeated_alert_devices"
        assert 'latest_alerts' in data, "Missing latest_alerts"
        
        print("✓ All required fields present")
        
    else:
        print(f"Error: {response.text}")
        
except Exception as e:
    print(f"Error testing analytics: {e}")

# Test GET /devices endpoint
print("\n\nTesting GET /devices endpoint...\n")

try:
    response = httpx.get('http://127.0.0.1:8000/devices', timeout=5)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        devices = response.json()
        print(f"Total devices returned: {len(devices)}")
        print(f"\nFirst 2 devices:")
        for device in devices[:2]:
            print(f"  - {device['device_id']}: {device['name']} ({device['device_type']}) {device['status']}")
        
        print("\n✓ Devices endpoint working!")
        
    else:
        print(f"Error: {response.text}")
        
except Exception as e:
    print(f"Error testing devices: {e}")

# Test health endpoint
print("\n\nTesting GET /health endpoint...\n")

try:
    response = httpx.get('http://127.0.0.1:8000/health', timeout=5)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {response.json()}")
        print("✓ Server is healthy!")
except Exception as e:
    print(f"Error: {e}")
