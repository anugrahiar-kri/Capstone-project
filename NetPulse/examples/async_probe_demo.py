"""
Async Probe Demo: Compare sequential vs concurrent device probing.

This demonstrates the value of async I/O when probing multiple devices.
"""
import asyncio
import time
from app.services.probe import simulate_device_probe


async def probe_devices_concurrent(device_ids: list[str]) -> list[dict]:
    """Probe multiple devices concurrently using asyncio.gather()."""
    print(f"\n--- Concurrent Probing ({len(device_ids)} devices) ---")
    start = time.time()
    
    tasks = [simulate_device_probe(device_id) for device_id in device_ids]
    results = await asyncio.gather(*tasks)
    
    elapsed = time.time() - start
    print(f"Completed in {elapsed:.2f} seconds")
    for result in results:
        print(f"  - Device {result['device_id']}: reachable={result['reachable']}")
    
    return results


async def probe_devices_sequential(device_ids: list[str]) -> list[dict]:
    """Probe multiple devices sequentially."""
    print(f"\n--- Sequential Probing ({len(device_ids)} devices) ---")
    start = time.time()
    
    results = []
    for device_id in device_ids:
        result = await simulate_device_probe(device_id)
        results.append(result)
        print(f"  - Device {result['device_id']}: reachable={result['reachable']}")
    
    elapsed = time.time() - start
    print(f"Completed in {elapsed:.2f} seconds")
    
    return results


async def main():
    """Run both sequential and concurrent probing demonstrations."""
    devices = [f"device-{i}" for i in range(1, 6)]
    
    print("=" * 50)
    print("NetPulse Async Probe Demonstration")
    print("=" * 50)
    print(f"Testing {len(devices)} devices with 0.2s simulated latency each")
    
    # Sequential approach
    seq_results = await probe_devices_sequential(devices)
    
    # Concurrent approach (should be much faster)
    conc_results = await probe_devices_concurrent(devices)
    
    print("\n" + "=" * 50)
    print("Summary: Async/concurrent gathering provides significant speedup")
    print("when multiple independent operations need to complete.")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
