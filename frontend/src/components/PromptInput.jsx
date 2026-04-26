import { useState } from 'react'

export default function PromptInput({ onSubmit, loading = false }) {
  const [prompt, setPrompt] = useState('')
  const [style, setStyle] = useState('cinematic')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (prompt.trim()) {
      onSubmit(prompt, style)
      setPrompt('')
    }
  }

  return (
    <div className="card">
      <h2>Generate AI Video</h2>
      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: '16px' }}>
          <label style={{ display: 'block', marginBottom: '8px', fontWeight: 500 }}>
            Video Topic
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Describe what you want the video to be about..."
            rows="4"
            disabled={loading}
            style={{ width: '100%', fontFamily: 'inherit' }}
          />
        </div>

        <div style={{ marginBottom: '16px' }}>
          <label style={{ display: 'block', marginBottom: '8px', fontWeight: 500 }}>
            Style
          </label>
          <select
            value={style}
            onChange={(e) => setStyle(e.target.value)}
            disabled={loading}
          >
            <option value="cinematic">Cinematic</option>
            <option value="documentary">Documentary</option>
            <option value="animation">Animation</option>
            <option value="dark">Dark</option>
            <option value="upbeat">Upbeat</option>
          </select>
        </div>

        <button
          type="submit"
          disabled={loading || !prompt.trim()}
          className="button-primary"
          style={{ width: '100%' }}
        >
          {loading ? 'Generating...' : 'Generate Video'}
        </button>
      </form>
    </div>
  )
}
