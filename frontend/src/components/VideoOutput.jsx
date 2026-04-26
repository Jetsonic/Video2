export default function VideoOutput({ data }) {
  if (!data) {
    return null
  }

  const { mp4_url, gif_url, title } = data

  return (
    <div className="card">
      <h3>Generated Video</h3>
      <p style={{ marginBottom: '16px', color: 'var(--text-muted)' }}>
        <strong>{title}</strong>
      </p>

      {gif_url && (
        <div style={{ marginBottom: '24px' }}>
          <h4 style={{ marginBottom: '12px' }}>Preview</h4>
          <img
            src={gif_url}
            alt="Video preview"
            style={{
              width: '100%',
              maxWidth: '500px',
              borderRadius: '8px',
              border: '1px solid var(--border)'
            }}
          />
        </div>
      )}

      {mp4_url && (
        <div style={{ marginBottom: '24px' }}>
          <h4 style={{ marginBottom: '12px' }}>Full Video</h4>
          <video
            controls
            style={{
              width: '100%',
              maxWidth: '600px',
              borderRadius: '8px',
              border: '1px solid var(--border)'
            }}
          >
            <source src={mp4_url} type="video/mp4" />
            Your browser does not support the video tag.
          </video>
        </div>
      )}

      <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
        {mp4_url && (
          <a
            href={mp4_url}
            download
            className="button-primary"
            style={{ textDecoration: 'none' }}
          >
            Download MP4
          </a>
        )}
        {gif_url && (
          <a
            href={gif_url}
            download
            className="button-secondary"
            style={{ textDecoration: 'none' }}
          >
            Download GIF
          </a>
        )}
      </div>
    </div>
  )
}
