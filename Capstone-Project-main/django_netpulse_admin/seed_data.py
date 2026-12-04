#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'netpulse_admin.settings')
django.setup()

from devices.models import Device

# Create sample devices
devices_data = [
    {
        'device_id': 'DEV-001',
        'name': 'Main Router - Office A',
        'device_type': 'router',
        'ip_address': '192.168.1.1',
        'status': 'online',
        'location': 'New York',
    },
    {
        'device_id': 'DEV-002',
        'name': 'Backup Server',
        'device_type': 'server',
        'ip_address': '192.168.1.100',
        'status': 'online',
        'location': 'New York',
    },
    {
        'device_id': 'DEV-003',
        'name': 'Firewall - Office A',
        'device_type': 'firewall',
        'ip_address': '192.168.1.254',
        'status': 'online',
        'location': 'New York',
    },
    {
        'device_id': 'DEV-004',
        'name': 'Network Switch - Office B',
        'device_type': 'switch',
        'ip_address': '192.168.2.1',
        'status': 'online',
        'location': 'Los Angeles',
    },
    {
        'device_id': 'DEV-005',
        'name': 'Router - Office B',
        'device_type': 'router',
        'ip_address': '192.168.2.2',
        'status': 'offline',
        'location': 'Los Angeles',
    },
]

for device_data in devices_data:
    if not Device.objects.filter(device_id=device_data['device_id']).exists():
        Device.objects.create(**device_data)
        print(f"Created device: {device_data['name']}")

print(f"\nTotal devices in database: {Device.objects.count()}")
