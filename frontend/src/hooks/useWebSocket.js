import { useEffect, useState, useRef } from 'react'
import { connectWebSocket } from '../api.js'

export function useWebSocket(jobId) {
  const [status, setStatus] = useState(null)
  const [error, setError] = useState(null)
  const wsRef = useRef(null)

  useEffect(() => {
    if (!jobId) return

    const handleMessage = (data) => {
      setStatus(data)
    }

    const handleError = (err) => {
      setError(err.message || 'WebSocket error')
    }

    wsRef.current = connectWebSocket(jobId, handleMessage, handleError)

    return () => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.close()
      }
    }
  }, [jobId])

  return { status, error }
}
