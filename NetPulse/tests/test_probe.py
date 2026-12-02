"""
Tests for async probe functionality.
"""
import pytest
from app.services.probe import simulate_device_probe


@pytest.mark.asyncio
async def test_simulate_device_probe_basic():
    """Test that probe returns expected structure."""
    result = await simulate_device_probe("test-device")
    
    assert "device_id" in result
    assert "reachable" in result
    assert "simulated" in result
    assert result["device_id"] == "test-device"
    assert result["reachable"] is True
    assert result["simulated"] is True


@pytest.mark.asyncio
async def test_simulate_device_probe_multiple():
    """Test concurrent probing of multiple devices."""
    import asyncio
    
    devices = ["device-1", "device-2", "device-3"]
    tasks = [simulate_device_probe(d) for d in devices]
    results = await asyncio.gather(*tasks)
    
    assert len(results) == 3
    for i, result in enumerate(results):
        assert result["device_id"] == devices[i]
        assert result["reachable"] is True
        assert result["simulated"] is True


@pytest.mark.asyncio
async def test_simulate_device_probe_timing():
    """Test that probe takes expected time (async sleep)."""
    import time
    
    start = time.time()
    await simulate_device_probe("test-device")
    elapsed = time.time() - start
    
    # Should take ~0.2 seconds (allow 0.05s tolerance for system variation)
    assert 0.15 <= elapsed <= 0.35, f"Expected ~0.2s, got {elapsed:.2f}s"
