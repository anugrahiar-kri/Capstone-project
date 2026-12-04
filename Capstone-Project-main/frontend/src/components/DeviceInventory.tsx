import React, { useState, useEffect } from 'react'
import { Input, Select, Button, Table } from './ui'

interface Device {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

interface DeviceInventoryProps {
  devices: Device[]
  loading: boolean
  onFilterChange: (filters: any) => Promise<void>
}

export const DeviceInventory: React.FC<DeviceInventoryProps> = ({ devices, loading, onFilterChange }) => {
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<'all' | 'online' | 'offline'>('all')
  const [deviceType, setDeviceType] = useState<'all' | 'router' | 'switch' | 'server'>('all')

  useEffect(() => {
    const filters: any = {}
    if (search) filters.search = search
    if (status !== 'all') filters.status = status
    if (deviceType !== 'all') filters.device_type = deviceType
    
    onFilterChange(filters)
  }, [search, status, deviceType, onFilterChange])

  const handleClearFilters = () => {
    setSearch('')
    setStatus('all')
    setDeviceType('all')
  }

  const rows = devices.map(device => [
    device.device_id,
    device.name,
    device.device_type,
    device.ip_address,
    <span style={{ color: device.status === 'online' ? 'green' : 'red', fontWeight: 'bold' }}>
      {device.status.toUpperCase()}
    </span>
  ])

  return (
    <div>
      <h2>Device Inventory</h2>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '15px', marginBottom: '20px' }}>
        <div>
          <label>Search</label>
          <Input
            placeholder="Search by ID, name, or IP..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        
        <div>
          <label>Status</label>
          <Select value={status} onChange={(e) => setStatus(e.target.value as any)}>
            <option value="all">All</option>
            <option value="online">Online</option>
            <option value="offline">Offline</option>
          </Select>
        </div>
        
        <div>
          <label>Device Type</label>
          <Select value={deviceType} onChange={(e) => setDeviceType(e.target.value as any)}>
            <option value="all">All</option>
            <option value="router">Router</option>
            <option value="switch">Switch</option>
            <option value="server">Server</option>
          </Select>
        </div>
        
        <div style={{ display: 'flex', alignItems: 'flex-end' }}>
          <Button variant="secondary" onClick={handleClearFilters}>
            Clear Filters
          </Button>
        </div>
      </div>

      {loading ? (
        <div>Loading...</div>
      ) : devices.length === 0 ? (
        <div>No devices found</div>
      ) : (
        <Table
          headers={['Device ID', 'Name', 'Type', 'IP Address', 'Status']}
          rows={rows}
        />
      )}
    </div>
  )
}
