import React from "react";
import { useState } from 'react'

export default function App() {
  const [url, setUrl] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  async function submit() {
    if (!url) return;
    setLoading(true)
    setResult(null)
    try {
      const r = await fetch('http://localhost:8000/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
      })
      const j = await r.json()
      setResult(j)
    } catch (e) {
      setResult({ error: String(e) })
    } finally {
      setLoading(false)
    }
  }

  const getScoreBadgeClass = (score) => {
    if (score >= 80) return 'badge-success';
    if (score >= 50) return 'badge-warning';
    return 'badge-danger';
  };

  return (
    <div className="container">
      <header className="header">
        <h1>AREP Prototype</h1>
        <p>Semantic Code Analysis & Quality Assessment</p>
      </header>

      <div className="input-group">
        <input
          className="input"
          value={url}
          onChange={e => setUrl(e.target.value)}
          placeholder="Enter GitHub Repository URL..."
          onKeyDown={e => e.key === 'Enter' && submit()}
        />
        <button className="button" onClick={submit} disabled={loading}>
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </div>

      {loading && (
        <div className="loading">
          <p>Cloning repository, generating embeddings, and analyzing code quality...</p>
        </div>
      )}

      {result && result.error && (
        <div className="error-message">
          Error: {result.error}
        </div>
      )}

      {result && !result.error && result.files && (
        <>
          <div className="summary-stats">
            <div className="stat-item">
              <span className="stat-value">{result.summary?.n_files || 0}</span>
              <span className="stat-label">Files Analyzed</span>
            </div>
            <div className="stat-item">
              <span className="stat-value">{result.summary?.n_clusters || 0}</span>
              <span className="stat-label">Semantic Clusters</span>
            </div>
          </div>

          <div className="results-grid">
            {result.files.map((file, i) => (
              <div key={i} className="card">
                <div className="card-header">
                  <span className="filename" title={file.file}>{file.file.split('/').pop()}</span>
                  <span className={`badge ${getScoreBadgeClass(file.quality_score)}`}>
                    QS: {file.quality_score}
                  </span>
                </div>
                <div className="card-body">
                  <div className="meta-row">
                    <span>Path:</span>
                    <span style={{ opacity: 0.7, fontSize: '0.8em' }}>{file.file}</span>
                  </div>
                  <div className="meta-row">
                    <span>Cluster:</span>
                    <span>{file.cluster}</span>
                  </div>
                  <div className="meta-row">
                    <span>Size:</span>
                    <span>{file.size} bytes</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
