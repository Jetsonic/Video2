const API_BASE = 'http://localhost:8000'

export async function getVoices() {
  const res = await fetch(`${API_BASE}/api/voices`)
  const data = await res.json()
  return data.voices
}

export async function getMusic() {
  const res = await fetch(`${API_BASE}/api/music`)
  const data = await res.json()
  return data.styles
}

export async function startGeneration(prompt, style, voice) {
  const res = await fetch(`${API_BASE}/api/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, style, voice })
  })
  const data = await res.json()
  return data.job_id
}

export async function getJobStatus(jobId) {
  const res = await fetch(`${API_BASE}/api/job/${jobId}`)
  return await res.json()
}

export function connectWebSocket(jobId, onMessage, onError) {
  const ws = new WebSocket(`ws://localhost:8000/ws/${jobId}`)

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data)
    onMessage(data)
  }

  ws.onerror = (error) => {
    onError(error)
  }

  ws.onopen = () => {
    // Send heartbeat every 30s
    setInterval(() => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send('ping')
      }
    }, 30000)
  }

  return ws
}
