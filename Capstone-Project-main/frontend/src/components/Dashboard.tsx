import React, { useEffect, useState } from 'react'
import { Card } from './ui'
import { AddDeviceForm } from './AddDeviceForm'
import { DeviceInventory } from './DeviceInventory'
import { useApi } from '../context/ApiContext'
import { authenticatedFetch } from '../api'

interface Device {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

interface Summary {
  total_devices: number
  online_count: number
  offline_count: number
  device_types: Array<'router' | 'switch' | 'server'>
}

export const Dashboard: React.FC = () => {
  const { devices, loading, error, fetchDevices, addDevice, refresh } = useApi()
  const [summary, setSummary] = useState<Summary | null>(null)

  useEffect(() => {
    fetchDevices()
  }, [fetchDevices])

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const response = await authenticatedFetch('/api/devices/summary')
        if (!response.ok) throw new Error('Failed to fetch summary')
        const data = await response.json()
        setSummary(data)
      } catch (err) {
        console.error('Error fetching summary:', err)
      }
    }

    fetchSummary()
  }, [devices])

  const handleFilterChange = async (filters: any) => {
    await fetchDevices(filters)
  }

  return (
    <div style={{ padding: '20px', fontFamily: 'system-ui, -apple-system, sans-serif' }}>
      <h1>NetPulse - Device Monitoring Dashboard</h1>

      {error && <div style={{ color: 'red', marginBottom: '20px' }}>Error: {error}</div>}

      {summary && (
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '15px',
          marginBottom: '30px'
        }}>
          <Card title="Total Devices" value={summary.total_devices} />
          <Card title="Online" value={summary.online_count} />
          <Card title="Offline" value={summary.offline_count} />
        </div>
      )}

      <div style={{ marginBottom: '30px' }}>
        <AddDeviceForm onSubmit={addDevice} loading={loading} />
      </div>

      <DeviceInventory devices={devices} loading={loading} onFilterChange={handleFilterChange} />

      <div style={{ marginTop: '20px', textAlign: 'center' }}>
        <button
          onClick={refresh}
          style={{
            padding: '10px 20px',
            backgroundColor: '#0066cc',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer'
          }}
        >
          Refresh
        </button>
      </div>
    </div>
  )
}
