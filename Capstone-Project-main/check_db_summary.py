import sqlite3

conn = sqlite3.connect('netpulse.db')
cursor = conn.cursor()

# Count devices
cursor.execute('SELECT COUNT(*) FROM devices')
device_count = cursor.fetchone()[0]

# Count by status
cursor.execute('SELECT status, COUNT(*) FROM devices GROUP BY status')
device_by_status = cursor.fetchall()

# Count by type
cursor.execute('SELECT device_type, COUNT(*) FROM devices GROUP BY device_type')
device_by_type = cursor.fetchall()

# Count alerts
cursor.execute('SELECT COUNT(*) FROM alerts')
alert_count = cursor.fetchone()[0]

# Count alerts by device
cursor.execute('SELECT device_id, COUNT(*) FROM alerts GROUP BY device_id')
alert_by_device = cursor.fetchall()

print(f'=== DATABASE SUMMARY ===')
print(f'\nDevices: {device_count} total')
for status, count in device_by_status:
    print(f'  - {status}: {count}')

for dtype, count in device_by_type:
    print(f'  - {dtype}: {count}')

print(f'\nAlerts: {alert_count} total')
for device_id, count in alert_by_device:
    print(f'  - {device_id}: {count} alert(s)')

# Show latest alerts
cursor.execute('SELECT device_id, message, timestamp FROM alerts ORDER BY timestamp DESC LIMIT 3')
latest = cursor.fetchall()
print(f'\nLatest 3 alerts:')
for device_id, message, ts in latest:
    print(f'  - {device_id}: {message} ({ts})')

conn.close()
