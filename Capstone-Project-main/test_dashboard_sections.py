#!/usr/bin/env python
"""
Test dashboard section navigation and API connectivity
"""
import requests
import json
import sys
import os

# Set UTF-8 encoding for output
os.environ['PYTHONIOENCODING'] = 'utf-8'

def test_dashboard_endpoints():
    """Test that all dashboard sections load correctly"""
    
    print("\n" + "="*70)
    print("[TEST] TESTING NETPULSE DASHBOARD SECTIONS")
    print("="*70 + "\n")
    
    base_url = "http://127.0.0.1:8000"
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Health Check
    print("TEST 1: Health Check")
    print("-" * 50)
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("[PASS] Health endpoint responding")
            print(f"   Status: {response.status_code}")
            tests_passed += 1
        else:
            print(f"[FAIL] Health returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"[FAIL] {e}")
        tests_failed += 1
    print()
    
    # Test 2: Analytics Endpoint (for Overview tab)
    print("TEST 2: Analytics Endpoint (for Overview)")
    print("-" * 50)
    try:
        response = requests.get(f"{base_url}/analytics/devices", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("[PASS] Analytics endpoint responding")
            print(f"   Total Devices: {data.get('total_devices', 'N/A')}")
            print(f"   Online Count: {data.get('online_count', 'N/A')}")
            print(f"   Total Alerts: {data.get('total_alerts', 'N/A')}")
            print(f"   Device Types: {', '.join(data.get('devices_by_type', {}).keys())}")
            tests_passed += 1
        else:
            print(f"[FAIL] Analytics returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"[FAIL] {e}")
        tests_failed += 1
    print()
    
    # Test 3: Devices Endpoint (for Inventory tab)
    print("TEST 3: Devices Endpoint (for Inventory)")
    print("-" * 50)
    try:
        response = requests.get(f"{base_url}/devices", timeout=5)
        if response.status_code == 200:
            devices = response.json()
            print("[PASS] Devices endpoint responding")
            print(f"   Total Devices Retrieved: {len(devices)}")
            if devices:
                print(f"   Sample Device: {devices[0].get('name', 'Unknown')}")
            tests_passed += 1
        else:
            print(f"[FAIL] Devices returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"[FAIL] {e}")
        tests_failed += 1
    print()
    
    # Test 4: Devices with Filters (for Inventory tab)
    print("TEST 4: Devices with Filters (Inventory filtering)")
    print("-" * 50)
    try:
        response = requests.get(f"{base_url}/devices?status=online", timeout=5)
        if response.status_code == 200:
            devices = response.json()
            print("[PASS] Devices filter (status=online) working")
            print(f"   Online Devices: {len(devices)}")
            tests_passed += 1
        else:
            print(f"[FAIL] Device filter returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"[FAIL] {e}")
        tests_failed += 1
    print()
    
    # Test 5: Alerts Endpoint (for Alert Analytics tab)
    print("TEST 5: Alerts Endpoint (for Alert Analytics)")
    print("-" * 50)
    try:
        response = requests.get(f"{base_url}/alerts", timeout=5)
        if response.status_code == 200:
            alerts = response.json()
            print("[PASS] Alerts endpoint responding")
            print(f"   Total Alerts: {len(alerts)}")
            # Count alerts per device
            device_alerts = {}
            for alert in alerts:
                dev_id = alert.get('device_id', 'Unknown')
                device_alerts[dev_id] = device_alerts.get(dev_id, 0) + 1
            repeated_alerts = {k: v for k, v in device_alerts.items() if v > 1}
            print(f"   Devices with repeated alerts: {len(repeated_alerts)}")
            if repeated_alerts:
                for dev, count in repeated_alerts.items():
                    print(f"      - {dev}: {count} alerts")
            tests_passed += 1
        else:
            print(f"[FAIL] Alerts returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"[FAIL] {e}")
        tests_failed += 1
    print()
    
    # Test 6: Documentation Endpoint
    print("TEST 6: API Documentation (Swagger)")
    print("-" * 50)
    try:
        response = requests.get(f"{base_url}/docs", timeout=5)
        if response.status_code == 200:
            print("[PASS] Swagger documentation available")
            print(f"   Status: {response.status_code}")
            tests_passed += 1
        else:
            print(f"[FAIL] Docs returned {response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"[FAIL] {e}")
        tests_failed += 1
    print()
    
    # Test 7: Dashboard HTML File
    print("TEST 7: Dashboard HTML File")
    print("-" * 50)
    try:
        dashboard_response = requests.get("http://localhost:8080/frontend/dashboard.html", timeout=5)
        if dashboard_response.status_code == 200:
            html = dashboard_response.text
            # Check for navigation links
            checks = {
                'href="#overview"': "Overview tab",
                'href="#analytics"': "Analytics tab",
                'href="#alerts"': "Alerts tab",
                'href="#inventory"': "Inventory tab",
                'href="#api"': "API tab",
                'id="overviewSection"': "Overview section",
                'id="analyticsSection"': "Analytics section",
                'id="alertsSection"': "Alerts section",
                'id="inventorySection"': "Inventory section",
                'id="apiSection"': "API section",
                'showSection': "Navigation handler",
            }
            
            found = sum(1 for check in checks.keys() if check in html)
            total = len(checks)
            
            print("[PASS] Dashboard HTML loaded")
            print(f"   File size: {len(html)} bytes")
            print(f"   Navigation elements found: {found}/{total}")
            
            missing = [v for k, v in checks.items() if k not in html]
            if missing:
                print(f"   [WARN] Missing: {', '.join(missing)}")
            else:
                print(f"   [OK] All navigation elements present")
            
            tests_passed += 1
        else:
            print(f"[FAIL] Dashboard returned {dashboard_response.status_code}")
            tests_failed += 1
    except Exception as e:
        print(f"[FAIL] {e}")
        tests_failed += 1
    print()
    
    # Summary
    print("="*70)
    print("[STATS] TEST SUMMARY")
    print("="*70)
    print(f"[PASS] Tests passed: {tests_passed}")
    print(f"[FAIL] Tests failed: {tests_failed}")
    success_rate = 100*tests_passed/(tests_passed + tests_failed) if tests_passed + tests_failed > 0 else 0
    print(f"[INFO] Success Rate: {tests_passed}/{tests_passed + tests_failed} ({success_rate:.1f}%)")
    print()
    
    if tests_failed == 0:
        print("[SUCCESS] ALL TESTS PASSED! Dashboard sections are working correctly.")
        print("\n[URLS] DASHBOARD URLS TO TEST:")
        print("   . http://localhost:8080/frontend/dashboard.html")
        print("   . http://localhost:8080/frontend/dashboard.html#overview")
        print("   . http://localhost:8080/frontend/dashboard.html#analytics")
        print("   . http://localhost:8080/frontend/dashboard.html#alerts")
        print("   . http://localhost:8080/frontend/dashboard.html#inventory")
        print("   . http://localhost:8080/frontend/dashboard.html#api")
        return 0
    else:
        print("[WARN] Some tests failed. Check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(test_dashboard_endpoints())
