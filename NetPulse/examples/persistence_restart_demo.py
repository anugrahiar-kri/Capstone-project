"""
Demonstrates that SQLite data persists across server restarts.
Run this script to verify Capstone 3 requirements.

Steps:
  1. Start the server: python -m uvicorn app.main:app --reload
  2. Run this script
  3. Stop the server (Ctrl+C)
  4. Restart the server
  5. Run this script again - should show same data
"""
import httpx
import json
import time
import sys

BASE_URL = "http://127.0.0.1:8000"

def add_device(device_id, name, device_type, ip_address):
    """Add a device via API."""
    with httpx.Client() as client:
        payload = {
            "device_id": device_id,
            "name": name,
            "device_type": device_type,
            "ip_address": ip_address,
            "status": "online"
        }
        response = client.post(f"{BASE_URL}/devices", json=payload)
        if response.status_code == 201:
            print(f"[OK] Created device: {device_id}")
            return True
        elif response.status_code == 409:
            print(f"[OK] Device already exists: {device_id}")
            return True
        else:
            print(f"[ERROR] Failed to create device: {response.status_code} - {response.text}")
            return False

def get_summary():
    """Get device summary."""
    with httpx.Client() as client:
        response = client.get(f"{BASE_URL}/devices/summary")
        if response.status_code == 200:
            return response.json()
        return None

def list_devices():
    """List all devices."""
    with httpx.Client() as client:
        response = client.get(f"{BASE_URL}/devices")
        if response.status_code == 200:
            return response.json()
        return []

def run_persistence_test():
    """Run the persistence test."""
    print("\n" + "="*70)
    print("CAPSTONE 3: PERSISTENCE ACROSS SERVER RESTART DEMONSTRATION")
    print("="*70 + "\n")
    
    # Try to connect to server
    max_retries = 5
    for attempt in range(max_retries):
        try:
            with httpx.Client(timeout=5) as client:
                client.get(f"{BASE_URL}/docs")
            break
        except (httpx.ConnectError, httpx.ReadTimeout):
            if attempt < max_retries - 1:
                print(f"[Waiting] Server not ready, attempt {attempt + 1}/{max_retries}...")
                time.sleep(1)
            else:
                print(f"[ERROR] Could not connect to server at {BASE_URL}")
                print("        Make sure to start the server first:")
                print("        python -m uvicorn app.main:app --reload")
                sys.exit(1)
    
    print("[OK] Connected to server\n")
    
    # Try adding devices
    print("PHASE 1: Add devices")
    print("-" * 70)
    devices_added = False
    for device_id in ["RTR-101", "SW-102", "FW-103"]:
        if add_device(device_id, f"Device {device_id}", "router" if device_id.startswith("RTR") else "switch", f"192.168.10.{device_id[-3:]}"):
            devices_added = True
    
    # Get summary
    print("\nPHASE 2: Check summary")
    print("-" * 70)
    summary = get_summary()
    if summary:
        print(f"Total devices: {summary['total_devices']}")
        print(f"Online: {summary['online_count']}")
        print(f"Offline: {summary['offline_count']}")
        print(f"Types: {summary['device_types']}")
    
    # List devices
    print("\nPHASE 3: List all devices")
    print("-" * 70)
    devices = list_devices()
    for device in devices:
        print(f"  - {device['device_id']:10} {device['device_type']:10} {device['status']}")
    
    print("\n" + "="*70)
    print("PERSISTENCE TEST COMPLETE")
    print("="*70)
    print("\nInstructions for verification:")
    print("  1. This script shows current database state")
    print("  2. Stop the server (Ctrl+C in the server window)")
    print("  3. Restart the server in the same window")
    print("  4. Run this script again")
    print("  5. Same devices should appear above, proving persistence")
    print("\nThe SQLite database (netpulse.db) stores all data durably")
    print()


if __name__ == "__main__":
    run_persistence_test()
