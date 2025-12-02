import React, { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import Dashboard from './components/Dashboard'

const API_URL = import.meta.env.VITE_API_URL || '/api'
const getWebSocketUrl = () => {
  const envUrl = import.meta.env.VITE_WS_URL
  if (envUrl) return envUrl
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${protocol}//${window.location.host}/ws`
}
const WS_URL = getWebSocketUrl()

function App() {
  const [devices, setDevices] = useState([])
  const [selectedDevice, setSelectedDevice] = useState(null)
  const [sensorData, setSensorData] = useState({})
  const [historicalData, setHistoricalData] = useState([])
  const [isConnected, setIsConnected] = useState(false)
  const [now, setNow] = useState(Date.now()) // Heartbeat for online status
  const wsRef = useRef(null)
  const reconnectTimeoutRef = useRef(null)
  const reconnectAttempts = useRef(0)

  // Heartbeat timer to force re-render every second
  useEffect(() => {
    const interval = setInterval(() => {
      setNow(Date.now())
    }, 1000)
    return () => clearInterval(interval)
  }, [])

  // WebSocket connection with reconnection logic
  const connectWebSocket = () => {
    try {
      const ws = new WebSocket(WS_URL)
      wsRef.current = ws

      ws.onopen = () => {
        console.log('WebSocket connected')
        setIsConnected(true)
        reconnectAttempts.current = 0
      }

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          if (data.type === 'sensor_data') {
            const deviceId = data.device_id
            
            // Update sensor data
            setSensorData(prev => ({
              ...prev,
              [deviceId]: {
                ...data,
                lastSeen: Date.now()
              }
            }))

            // Add device to list if new
            setDevices(prev => {
              if (!prev.includes(deviceId)) {
                return [...prev, deviceId]
              }
              return prev
            })
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error)
        }
      }

      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        setIsConnected(false)
      }

      ws.onclose = () => {
        console.log('WebSocket disconnected')
        setIsConnected(false)
        
        // Reconnect with exponential backoff
        const delay = Math.min(1000 * Math.pow(2, reconnectAttempts.current), 30000)
        reconnectAttempts.current++
        
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log(`Reconnecting... (attempt ${reconnectAttempts.current})`)
          connectWebSocket()
        }, delay)
      }
    } catch (error) {
      console.error('Error connecting WebSocket:', error)
      setIsConnected(false)
    }
  }

  // Fetch historical data when device is selected
  useEffect(() => {
    if (selectedDevice) {
      fetchHistoricalData(selectedDevice)
    }
  }, [selectedDevice])

  const fetchHistoricalData = async (deviceId) => {
    try {
      const response = await axios.get(`${API_URL}/data/history`, {
        params: { device_id: deviceId, limit: 20 }
      })
      setHistoricalData(response.data.reverse()) // Reverse to show oldest first
    } catch (error) {
      console.error('Error fetching historical data:', error)
    }
  }

  // Initialize WebSocket on mount
  useEffect(() => {
    connectWebSocket()
    
    // Fetch initial device list
    const fetchDevices = async () => {
      try {
        const response = await axios.get(`${API_URL}/devices`)
        setDevices(response.data.devices)
        if (response.data.devices.length > 0 && !selectedDevice) {
          setSelectedDevice(response.data.devices[0])
        }
      } catch (error) {
        console.error('Error fetching devices:', error)
      }
    }
    
    fetchDevices()

    return () => {
      if (wsRef.current) {
        wsRef.current.close()
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current)
      }
    }
  }, [])

  // Update historical data when new data arrives for selected device
  useEffect(() => {
    if (selectedDevice && sensorData[selectedDevice]) {
      const newData = sensorData[selectedDevice]
      setHistoricalData(prev => {
        const updated = [...prev]
        // Add or update latest reading
        if (updated.length === 0 || updated[updated.length - 1].timestamp !== newData.timestamp) {
          updated.push({
            device_id: newData.device_id,
            temperature: newData.temperature,
            humidity: newData.humidity,
            timestamp: newData.timestamp
          })
          // Keep only last 20 readings
          if (updated.length > 20) {
            updated.shift()
          }
        } else {
          // Update last reading if same timestamp
          updated[updated.length - 1] = {
            device_id: newData.device_id,
            temperature: newData.temperature,
            humidity: newData.humidity,
            timestamp: newData.timestamp
          }
        }
        return updated
      })
    }
  }, [selectedDevice, sensorData])

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Dashboard
        devices={devices}
        selectedDevice={selectedDevice}
        onDeviceSelect={setSelectedDevice}
        sensorData={sensorData}
        historicalData={historicalData}
        isConnected={isConnected}
        now={now}
      />
    </div>
  )
}

export default App
