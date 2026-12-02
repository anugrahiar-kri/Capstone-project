from pydantic import BaseModel, field_validator
from ipaddress import IPv4Address
from typing import Literal
from datetime import datetime


class DeviceCreate(BaseModel):
    device_id: str
    name: str
    device_type: Literal["router", "switch", "server"]
    ip_address: str
    status: Literal["online", "offline"] = "online"

    @field_validator("ip_address")
    @classmethod
    def validate_ipv4(cls, v: str) -> str:
        try:
            IPv4Address(v)
            return v
        except ValueError:
            raise ValueError("Invalid IPv4 address")


class DeviceResponse(BaseModel):
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: str


class StatusUpdate(BaseModel):
    status: Literal["online", "offline"]


class AlertResponse(BaseModel):
    device_id: str
    message: str
    timestamp: str


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[str]


class ProbeResponse(BaseModel):
    device_id: str
    reachable: bool
    simulated: bool
