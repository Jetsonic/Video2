import { useState, useEffect } from 'react'
import { getVoices } from '../api.js'

export default function VoiceSelector({ onVoiceSelect, disabled = false }) {
  const [voices, setVoices] = useState([])
  const [selected, setSelected] = useState('v2')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getVoices()
      .then(setVoices)
      .finally(() => setLoading(false))
  }, [])

  const handleChange = (e) => {
    const voice = e.target.value
    setSelected(voice)
    onVoiceSelect(voice)
  }

  return (
    <div className="card">
      <h3>Voice</h3>
      <select
        value={selected}
        onChange={handleChange}
        disabled={disabled || loading}
        style={{ width: '100%' }}
      >
        {voices.map((voice) => (
          <option key={voice} value={voice}>
            {voice}
          </option>
        ))}
      </select>
    </div>
  )
}
