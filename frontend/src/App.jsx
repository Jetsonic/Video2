import { useState } from 'react'
import PromptInput from './components/PromptInput.jsx'
import VoiceSelector from './components/VoiceSelector.jsx'
import ProgressPanel from './components/ProgressPanel.jsx'
import VideoOutput from './components/VideoOutput.jsx'
import { startGeneration, getJobStatus } from './api.js'
import './App.css'

export default function App() {
  const [jobId, setJobId] = useState(null)
  const [generating, setGenerating] = useState(false)
  const [voice, setVoice] = useState('v2')
  const [videoData, setVideoData] = useState(null)
  const [error, setError] = useState(null)

  const handleSubmit = async (prompt, style) => {
    setGenerating(true)
    setError(null)
    setVideoData(null)

    try {
      const newJobId = await startGeneration(prompt, style, voice)
      setJobId(newJobId)

      // Poll for completion
      const pollInterval = setInterval(async () => {
        try {
          const status = await getJobStatus(newJobId)
          if (status.stage === 'done') {
            clearInterval(pollInterval)
            setVideoData(status.data)
            setGenerating(false)
          } else if (status.stage === 'error') {
            clearInterval(pollInterval)
            setError(status.message || 'Generation failed')
            setGenerating(false)
          }
        } catch (err) {
          console.error('Poll error:', err)
        }
      }, 1000)
    } catch (err) {
      setError(err.message || 'Failed to start generation')
      setGenerating(false)
    }
  }

  const handleReset = () => {
    setJobId(null)
    setGenerating(false)
    setVideoData(null)
    setError(null)
  }

  return (
    <div className="container">
      <header style={{ marginBottom: '40px', textAlign: 'center' }}>
        <h1 style={{ fontSize: '32px', marginBottom: '8px' }}>
          AI Video Generator
        </h1>
        <p style={{ color: 'var(--text-muted)' }}>
          Create stunning videos with AI-powered script generation and visual synthesis
        </p>
      </header>

      {error && (
        <div style={{
          background: '#ef444433',
          border: '1px solid #ef4444',
          padding: '16px',
          borderRadius: '8px',
          marginBottom: '24px'
        }}>
          <strong>Error:</strong> {error}
        </div>
      )}

      {!generating && !jobId && (
        <>
          <PromptInput onSubmit={handleSubmit} loading={generating} />
          <VoiceSelector onVoiceSelect={setVoice} disabled={generating} />
        </>
      )}

      {jobId && (
        <>
          <ProgressPanel jobId={jobId} />
          {videoData && <VideoOutput data={videoData} />}
        </>
      )}

      {videoData && (
        <div style={{ textAlign: 'center', marginTop: '24px' }}>
          <button
            onClick={handleReset}
            className="button-secondary"
          >
            Generate Another Video
          </button>
        </div>
      )}
    </div>
  )
}
