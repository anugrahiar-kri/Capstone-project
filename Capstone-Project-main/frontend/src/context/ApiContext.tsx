import React, { createContext, useContext, useState, useCallback } from 'react'
import { authenticatedFetch } from '../api'

interface Device {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

interface ApiContextType {
  devices: Device[]
  loading: boolean
  error: string | null
  fetchDevices: (filters?: {
    status?: 'online' | 'offline'
    device_type?: 'router' | 'switch' | 'server'
    search?: string
    limit?: number
    offset?: number
  }) => Promise<void>
  addDevice: (device: Omit<Device, 'device_id'> & { device_id?: string }) => Promise<void>
  refresh: () => Promise<void>
}

const ApiContext = createContext<ApiContextType | undefined>(undefined)

export const ApiProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchDevices = useCallback(async (filters?: any) => {
    setLoading(true)
    setError(null)
    try {
      const params = new URLSearchParams()
      if (filters?.status) params.append('status', filters.status)
      if (filters?.device_type) params.append('device_type', filters.device_type)
      if (filters?.search) params.append('search', filters.search)
      if (filters?.limit) params.append('limit', filters.limit.toString())
      if (filters?.offset) params.append('offset', filters.offset.toString())

      const url = `/api/devices${params.toString() ? '?' + params.toString() : ''}`
      const response = await authenticatedFetch(url)
      if (!response.ok) throw new Error('Failed to fetch devices')
      const data = await response.json()
      setDevices(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
    } finally {
      setLoading(false)
    }
  }, [])

  const addDevice = useCallback(async (device: any) => {
    setLoading(true)
    setError(null)
    try {
      const response = await authenticatedFetch('/api/devices', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(device)
      })
      if (!response.ok) throw new Error('Failed to add device')
      await fetchDevices()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
      throw err
    } finally {
      setLoading(false)
    }
  }, [fetchDevices])

  const refresh = useCallback(() => fetchDevices(), [fetchDevices])

  return (
    <ApiContext.Provider value={{ devices, loading, error, fetchDevices, addDevice, refresh }}>
      {children}
    </ApiContext.Provider>
  )
}

export const useApi = () => {
  const context = useContext(ApiContext)
  if (!context) throw new Error('useApi must be used within ApiProvider')
  return context
}
