import { useRef, useState } from 'react'
import './UploadSection.css'

export default function UploadSection({ onUpload }) {
  const inputRef = useRef()
  const [dragging, setDragging] = useState(false)
  const [fileName, setFileName] = useState('')

  const handleFile = (file) => {
    if (!file) return
    setFileName(file.name)
    onUpload(file)
  }

  const onDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    handleFile(file)
  }

  return (
    <div
      className={`drop-zone ${dragging ? 'dragging' : ''}`}
      onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      onClick={() => inputRef.current.click()}
      role="button"
      tabIndex={0}
      aria-label="Upload CSV file"
      onKeyDown={(e) => e.key === 'Enter' && inputRef.current.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".csv"
        style={{ display: 'none' }}
        onChange={(e) => handleFile(e.target.files[0])}
      />
      <div className="drop-icon">📂</div>
      {fileName ? (
        <p className="drop-filename">{fileName}</p>
      ) : (
        <>
          <p className="drop-title">Drop your CSV here or click to browse</p>
          <p className="drop-hint">Required columns: customer_id, name, email, purchase_history, segment</p>
        </>
      )}
    </div>
  )
}
