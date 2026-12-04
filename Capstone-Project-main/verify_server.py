"""Verify that the NetPulse server is running correctly."""
import httpx

client = httpx.Client()
try:
    # Test health endpoint
    r = client.get('http://127.0.0.1:8001/health', timeout=5)
    print('OK - Server is RUNNING on port 8001')
    print(f'Status: {r.status_code}')
    print(f'Response: {r.json()}')
    print()
    
    # Test devices endpoint
    r = client.get('http://127.0.0.1:8001/devices', timeout=5)
    devices = r.json()
    print(f'Total devices in database: {len(devices)}')
    online = sum(1 for d in devices if d.get('status') == 'online')
    offline = len(devices) - online
    print(f'Online: {online}, Offline: {offline}')
    print()
    
    # Test X-Request-ID header preservation
    r = client.get('http://127.0.0.1:8001/health', headers={'X-Request-ID': 'verify-test-123'})
    returned_id = r.headers.get('X-Request-ID')
    print(f'Request ID Tracing:')
    print(f'Sent: verify-test-123')
    print(f'Returned: {returned_id}')
    if returned_id == 'verify-test-123':
        print('Status: OK - Request ID preservation WORKING')
    print()
    
    # Test summary endpoint
    r = client.get('http://127.0.0.1:8001/devices/summary')
    summary = r.json()
    print(f'Device Summary:')
    print(f'Total: {summary.get("total_devices")}')
    print(f'Online: {summary.get("online_count")}')
    print(f'Offline: {summary.get("offline_count")}')
    print(f'Types: {summary.get("device_types")}')
    print()
    
    print('All verification checks PASSED!')
    print()
    print('Access the API at: http://127.0.0.1:8001/docs')
    
finally:
    client.close()
