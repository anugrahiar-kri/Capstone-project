from datetime import datetime
from ipaddress import IPv4Address
from typing import Literal

from pydantic import BaseModel, ConfigDict

DeviceType = Literal["router", "switch", "server"]
DeviceStatus = Literal["online", "offline"]


class DeviceCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "device_id": "RTR-101",
                    "name": "Branch Router",
                    "device_type": "router",
                    "ip_address": "192.168.10.1",
                    "status": "online",
                }
            ]
        }
    )

    device_id: str
    name: str
    device_type: DeviceType
    ip_address: IPv4Address
    status: DeviceStatus = "online"


class DeviceResponse(DeviceCreate):
    pass


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[DeviceType]


class StatusUpdate(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{"status": "offline"}]})

    status: DeviceStatus


class AlertResponse(BaseModel):
    device_id: str
    message: str
    timestamp: datetime


class DeviceTypeCount(BaseModel):
    online: int
    offline: int


class DeviceTypeAnalytics(BaseModel):
    router: DeviceTypeCount
    switch: DeviceTypeCount
    server: DeviceTypeCount


class AlertPerDevice(BaseModel):
    device_id: str
    alert_count: int


class LatestAlert(BaseModel):
    device_id: str
    alert_message: str
    timestamp: datetime


class AnalyticsResponse(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    devices_by_type: DeviceTypeAnalytics
    total_alerts: int
    alert_counts_per_device: list[AlertPerDevice]
    repeated_alert_devices: list[str]
    latest_alerts: list[LatestAlert]

