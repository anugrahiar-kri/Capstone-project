import asyncio


async def simulate_device_probe(device_id: str) -> dict:
    """
    Simulate checking device reachability with async I/O.
    Does not change device status or generate alerts.
    """
    await asyncio.sleep(0.2)
    return {
        "device_id": device_id,
        "reachable": True,
        "simulated": True
    }
