import React, { useState } from 'react'
import { Button, Input, Select } from './ui'

interface Device {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

interface AddDeviceFormProps {
  onSubmit: (device: Omit<Device, 'device_id'> & { device_id?: string }) => Promise<void>
  loading: boolean
}

export const AddDeviceForm: React.FC<AddDeviceFormProps> = ({ onSubmit, loading }) => {
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    device_id: '',
    name: '',
    device_type: 'router' as const,
    ip_address: '',
    status: 'online' as const
  })
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    setSuccess(false)

    try {
      await onSubmit(formData)
      setSuccess(true)
      setFormData({ device_id: '', name: '', device_type: 'router', ip_address: '', status: 'online' })
      setTimeout(() => {
        setShowForm(false)
        setSuccess(false)
      }, 2000)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add device')
    }
  }

  if (!showForm) {
    return <Button onClick={() => setShowForm(true)}>+ Add Device</Button>
  }

  return (
    <div style={{
      border: '1px solid #ddd',
      borderRadius: '8px',
      padding: '20px',
      marginBottom: '20px',
      backgroundColor: '#fafafa'
    }}>
      <h3>Add New Device</h3>
      {error && <div style={{ color: 'red', marginBottom: '10px' }}>{error}</div>}
      {success && <div style={{ color: 'green', marginBottom: '10px' }}>Device added successfully!</div>}
      
      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: '12px' }}>
          <label>Device ID (optional)</label>
          <Input name="device_id" value={formData.device_id} onChange={handleChange} />
        </div>
        
        <div style={{ marginBottom: '12px' }}>
          <label>Name *</label>
          <Input name="name" value={formData.name} onChange={handleChange} required />
        </div>
        
        <div style={{ marginBottom: '12px' }}>
          <label>Type *</label>
          <Select name="device_type" value={formData.device_type} onChange={handleChange}>
            <option value="router">Router</option>
            <option value="switch">Switch</option>
            <option value="server">Server</option>
          </Select>
        </div>
        
        <div style={{ marginBottom: '12px' }}>
          <label>IP Address *</label>
          <Input name="ip_address" value={formData.ip_address} onChange={handleChange} required />
        </div>
        
        <div style={{ marginBottom: '12px' }}>
          <label>Status</label>
          <Select name="status" value={formData.status} onChange={handleChange}>
            <option value="online">Online</option>
            <option value="offline">Offline</option>
          </Select>
        </div>
        
        <div style={{ display: 'flex', gap: '10px' }}>
          <Button type="submit" disabled={loading}>
            {loading ? 'Adding...' : 'Add Device'}
          </Button>
          <Button type="button" variant="secondary" onClick={() => setShowForm(false)}>
            Cancel
          </Button>
        </div>
      </form>
    </div>
  )
}
