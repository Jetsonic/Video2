import { useWebSocket } from '../hooks/useWebSocket.js'

export default function ProgressPanel({ jobId }) {
  const { status, error } = useWebSocket(jobId)

  if (!status) {
    return (
      <div className="card">
        <p style={{ color: 'var(--text-muted)' }}>Waiting for updates...</p>
      </div>
    )
  }

  const getStageColor = (stage) => {
    if (status.stage === stage) return 'var(--primary)'
    if (status.progress > getStageProgress(stage)) return 'var(--success)'
    return 'var(--text-muted)'
  }

  const getStageProgress = (stage) => {
    const stages = {
      'script_gen': 20,
      'scene_image': 50,
      'scene_audio': 70,
      'assembling': 90,
      'done': 100
    }
    return stages[stage] || 0
  }

  const stages = ['script_gen', 'scene_image', 'scene_audio', 'assembling', 'done']

  return (
    <div className="card">
      <h3>Generation Progress</h3>

      {error && (
        <div style={{ background: '#ef444433', border: '1px solid #ef4444', padding: '12px', borderRadius: '6px', marginBottom: '16px' }}>
          <strong>Error:</strong> {error}
        </div>
      )}

      {status.stage === 'error' && status.message && (
        <div style={{ background: '#ef444433', border: '1px solid #ef4444', padding: '12px', borderRadius: '6px', marginBottom: '16px' }}>
          <strong>Error:</strong> {status.message}
        </div>
      )}

      <div style={{ marginBottom: '20px' }}>
        {stages.map((stage) => (
          <div key={stage} style={{ marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div
              style={{
                width: '12px',
                height: '12px',
                borderRadius: '50%',
                background: getStageColor(stage),
                flexShrink: 0
              }}
            />
            <span style={{ color: getStageColor(stage), fontSize: '14px' }}>
              {stage.replace(/_/g, ' ').toUpperCase()}
            </span>
          </div>
        ))}
      </div>

      <div style={{ marginBottom: '12px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '14px', fontWeight: 500 }}>{status.message}</span>
          <span style={{ fontSize: '14px', color: 'var(--text-muted)' }}>{status.progress}%</span>
        </div>
        <div className="progress-bar">
          <div
            className="progress-fill"
            style={{ width: `${status.progress}%` }}
          />
        </div>
      </div>
    </div>
  )
}
