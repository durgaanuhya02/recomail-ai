import { useState } from 'react'
import './EmailCards.css'

const SEGMENT_META = {
  budget:  { label: 'Budget',  color: '#d1fae5', text: '#065f46', icon: '💚' },
  mid:     { label: 'Mid',     color: '#dbeafe', text: '#1e40af', icon: '💙' },
  premium: { label: 'Premium', color: '#ede9fe', text: '#5b21b6', icon: '💜' },
}

function EmailCard({ email, index, onEdit }) {
  const [expanded, setExpanded] = useState(false)
  const [editing, setEditing] = useState(false)
  const meta = SEGMENT_META[email.segment] || { label: email.segment, color: '#f1f5f9', text: '#334155', icon: '📧' }

  if (email.error) {
    return (
      <div className="email-card error-card">
        <div className="card-top">
          <span className="card-index">#{index + 1}</span>
          <span className="card-name">{email.name}</span>
          <span className="error-badge">⚠ Generation failed</span>
        </div>
        <p className="error-msg">{email.error}</p>
      </div>
    )
  }

  return (
    <div className="email-card">
      <div className="card-top">
        <span className="card-index">#{index + 1}</span>
        <div className="card-meta">
          <span className="card-name">{email.name}</span>
          <span className="card-email-addr">{email.email_address}</span>
        </div>
        <span
          className="segment-pill"
          style={{ background: meta.color, color: meta.text }}
        >
          {meta.icon} {meta.label}
        </span>
        <div className="card-actions">
          <button
            className="btn btn-outline btn-sm"
            onClick={() => { setEditing(!editing); setExpanded(true) }}
            aria-label={editing ? 'Stop editing' : 'Edit email'}
          >
            {editing ? '✓ Done' : '✏ Edit'}
          </button>
          <button
            className="btn btn-outline btn-sm"
            onClick={() => setExpanded(!expanded)}
            aria-expanded={expanded}
          >
            {expanded ? '▲ Collapse' : '▼ Expand'}
          </button>
        </div>
      </div>

      <div className="card-subject">
        {editing ? (
          <input
            className="edit-input"
            value={email.subject}
            onChange={(e) => onEdit(index, 'subject', e.target.value)}
            aria-label="Subject line"
          />
        ) : (
          <p><strong>Subject:</strong> {email.subject}</p>
        )}
      </div>

      {expanded && (
        <div className="card-body-wrap">
          <label className="field-label">Email Body</label>
          {editing ? (
            <textarea
              className="edit-textarea"
              rows={8}
              value={email.body}
              onChange={(e) => onEdit(index, 'body', e.target.value)}
              aria-label="Email body"
            />
          ) : (
            <pre className="email-body">{email.body}</pre>
          )}

          <label className="field-label">Call to Action</label>
          {editing ? (
            <input
              className="edit-input"
              value={email.cta}
              onChange={(e) => onEdit(index, 'cta', e.target.value)}
              aria-label="Call to action"
            />
          ) : (
            <p className="cta-text">{email.cta}</p>
          )}
        </div>
      )}
    </div>
  )
}

export default function EmailCards({ emails, onEdit }) {
  return (
    <div className="email-cards">
      <p className="cards-count">{emails.length} email{emails.length !== 1 ? 's' : ''} generated</p>
      {emails.map((email, i) => (
        <EmailCard key={email.customer_id} email={email} index={i} onEdit={onEdit} />
      ))}
    </div>
  )
}
