import React, { useEffect, useState } from 'react'
import { Card, Table } from './ui'
import { authenticatedFetch } from '../api'

interface Analytics {
  total_devices: number
  online_count: number
  offline_count: number
  devices_by_type: {
    router: { online: number; offline: number }
    switch: { online: number; offline: number }
    server: { online: number; offline: number }
  }
  total_alerts: number
  alert_counts_per_device: Array<{ device_id: string; alert_count: number }>
  repeated_alert_devices: string[]
  latest_alerts: Array<{ device_id: string; alert_message: string; timestamp: string }>
}

export const Analytics: React.FC = () => {
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const response = await authenticatedFetch('/api/analytics/devices')
        if (!response.ok) throw new Error('Failed to fetch analytics')
        const data = await response.json()
        setAnalytics(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error')
      } finally {
        setLoading(false)
      }
    }

    fetchAnalytics()
    const interval = setInterval(fetchAnalytics, 10000)
    return () => clearInterval(interval)
  }, [])

  if (loading) return <div>Loading analytics...</div>
  if (error) return <div style={{ color: 'red' }}>Error: {error}</div>
  if (!analytics) return <div>No analytics data</div>

  const alertRows = analytics.latest_alerts.map(alert => [
    new Date(alert.timestamp).toLocaleString(),
    alert.device_id,
    alert.alert_message
  ])

  const repeatedDeviceRows = analytics.repeated_alert_devices.map(device_id => {
    const count = analytics.alert_counts_per_device.find(a => a.device_id === device_id)?.alert_count || 0
    return [device_id, count]
  })

  return (
    <div>
      <h2>Analytics & Alerts</h2>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '15px', marginBottom: '20px' }}>
        <Card title="Total Devices" value={analytics.total_devices} />
        <Card title="Online Devices" value={analytics.online_count} subtitle="Percentage" />
        <Card title="Offline Devices" value={analytics.offline_count} subtitle="Percentage" />
        <Card title="Total Alerts" value={analytics.total_alerts} />
      </div>

      <div style={{ marginBottom: '30px', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '20px' }}>
        <h3>Devices by Type</h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '20px' }}>
          <div>
            <div style={{ fontSize: '14px', color: '#666' }}>Routers</div>
            <div style={{ fontSize: '24px', fontWeight: 'bold', marginTop: '8px' }}>
              <span style={{ color: 'green' }}>{analytics.devices_by_type.router.online}</span>
              {' / '}
              <span style={{ color: 'red' }}>{analytics.devices_by_type.router.offline}</span>
            </div>
          </div>
          <div>
            <div style={{ fontSize: '14px', color: '#666' }}>Switches</div>
            <div style={{ fontSize: '24px', fontWeight: 'bold', marginTop: '8px' }}>
              <span style={{ color: 'green' }}>{analytics.devices_by_type.switch.online}</span>
              {' / '}
              <span style={{ color: 'red' }}>{analytics.devices_by_type.switch.offline}</span>
            </div>
          </div>
          <div>
            <div style={{ fontSize: '14px', color: '#666' }}>Servers</div>
            <div style={{ fontSize: '24px', fontWeight: 'bold', marginTop: '8px' }}>
              <span style={{ color: 'green' }}>{analytics.devices_by_type.server.online}</span>
              {' / '}
              <span style={{ color: 'red' }}>{analytics.devices_by_type.server.offline}</span>
            </div>
          </div>
        </div>
      </div>

      {analytics.repeated_alert_devices.length > 0 && (
        <div style={{ marginBottom: '30px', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '20px' }}>
          <h3>Devices with Multiple Alerts</h3>
          <Table
            headers={['Device ID', 'Alert Count']}
            rows={repeatedDeviceRows}
          />
        </div>
      )}

      {analytics.latest_alerts.length > 0 && (
        <div style={{ marginBottom: '30px', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '20px' }}>
          <h3>Latest Alerts</h3>
          <Table
            headers={['Timestamp', 'Device', 'Message']}
            rows={alertRows}
          />
        </div>
      )}
    </div>
  )
}
