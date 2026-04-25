import { useState, useEffect } from 'react'
import axios from 'axios'
import UploadSection from './components/UploadSection'
import PreviewTable from './components/PreviewTable'
import GenerateSection from './components/GenerateSection'
import EmailCards from './components/EmailCards'
import ProgressBar from './components/ProgressBar'
import './App.css'

const API = ''  // proxied via vite

export default function App() {
  const [uploadResult, setUploadResult] = useState(null)
  const [emails, setEmails] = useState([])
  const [generating, setGenerating] = useState(false)
  const [progress, setProgress] = useState(0)
  const [genStats, setGenStats] = useState(null)
  const [error, setError] = useState('')
  const [provider, setProvider] = useState('gemini')

  // Fetch active provider from backend on mount
  useEffect(() => {
    axios.get(`${API}/config`)
      .then(({ data }) => setProvider(data.provider))
      .catch(() => {})
  }, [])

  const handleUpload = async (file) => {
    setError('')
    setUploadResult(null)
    setEmails([])
    setGenStats(null)
    const form = new FormData()
    form.append('file', file)
    try {
      const { data } = await axios.post(`${API}/upload`, form)
      setUploadResult(data)
    } catch (e) {
      setError(e.response?.data?.detail || 'Upload failed')
    }
  }

  const handleGenerate = async () => {
    setError('')
    setGenerating(true)
    setProgress(0)
    setEmails([])

    // Simulate progress while waiting (real SSE would be ideal)
    const total = uploadResult?.valid_rows || 1
    let tick = 0
    const interval = setInterval(() => {
      tick += 1
      setProgress(Math.min(Math.round((tick / (total * 2)) * 90), 90))
    }, 400)

    try {
      const { data } = await axios.post(`${API}/generate`, { provider })
      clearInterval(interval)
      setProgress(100)
      setEmails(data.emails)
      setGenStats({ total: data.total, succeeded: data.succeeded, failed: data.failed })
    } catch (e) {
      clearInterval(interval)
      const status = e.response?.status
      const detail = e.response?.data?.detail || ''
      if (status === 401 || detail.toLowerCase().includes('api key') || detail.toLowerCase().includes('invalid_api_key')) {
        setError('API key is missing or invalid. Please configure your .env file with a valid Gemini API key and restart the backend.')
      } else {
        setError(detail || 'Generation failed. Please try again.')
      }
    } finally {
      setGenerating(false)
    }
  }

  const handleDownload = () => {
    window.open(`${API}/download`, '_blank')
  }

  const handleEmailEdit = (idx, field, value) => {
    setEmails(prev => prev.map((e, i) => i === idx ? { ...e, [field]: value } : e))
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">✉️</span>
            <div>
              <h1>RecoMail AI</h1>
              <p>Personalized Retail Outreach Generator</p>
            </div>
          </div>
        </div>
      </header>

      <main className="app-main">
        {error && (
          <div className="alert alert-error" role="alert">
            <span>⚠️</span> {error}
            <button className="alert-close" onClick={() => setError('')}>✕</button>
          </div>
        )}

        <div className="steps">
          {/* Step 1 */}
          <section className="card step">
            <div className="step-header">
              <span className="step-badge">1</span>
              <h2>Upload Customer CSV</h2>
            </div>
            <UploadSection onUpload={handleUpload} />
            {uploadResult && <PreviewTable result={uploadResult} />}
          </section>

          {/* Step 2 */}
          <section className={`card step ${!uploadResult ? 'step-disabled' : ''}`}>
            <div className="step-header">
              <span className="step-badge">2</span>
              <h2>Generate Emails</h2>
            </div>
            <GenerateSection
              disabled={!uploadResult || generating}
              provider={provider}
              onProviderChange={setProvider}
              onGenerate={handleGenerate}
              generating={generating}
            />
            {generating && (
              <ProgressBar
                value={progress}
                label={`Generating emails… ${progress}%`}
              />
            )}
            {genStats && !generating && (
              <div className="gen-stats">
                <span className="stat success">✓ {genStats.succeeded} succeeded</span>
                {genStats.failed > 0 && (
                  <span className="stat danger">✗ {genStats.failed} failed</span>
                )}
              </div>
            )}
          </section>

          {/* Step 3 */}
          {emails.length > 0 && (
            <section className="card step">
              <div className="step-header">
                <span className="step-badge">3</span>
                <h2>Preview &amp; Download</h2>
                <button className="btn btn-success ml-auto" onClick={handleDownload}>
                  ⬇ Download CSV
                </button>
              </div>
              <EmailCards emails={emails} onEdit={handleEmailEdit} />
            </section>
          )}
        </div>
      </main>
    </div>
  )
}
