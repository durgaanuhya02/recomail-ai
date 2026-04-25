import './PreviewTable.css'

const SEGMENT_COLORS = {
  budget: '#d1fae5',
  mid: '#dbeafe',
  premium: '#ede9fe',
}
const SEGMENT_TEXT = {
  budget: '#065f46',
  mid: '#1e40af',
  premium: '#5b21b6',
}

export default function PreviewTable({ result }) {
  const { total_rows, valid_rows, skipped_rows, preview, warnings } = result

  return (
    <div className="preview-wrap">
      <div className="preview-stats">
        <span className="pstat">📋 Total rows: <strong>{total_rows}</strong></span>
        <span className="pstat success">✓ Valid: <strong>{valid_rows}</strong></span>
        {skipped_rows > 0 && (
          <span className="pstat warn">⚠ Skipped: <strong>{skipped_rows}</strong></span>
        )}
      </div>

      {warnings.length > 0 && (
        <details className="warnings">
          <summary>{warnings.length} warning{warnings.length > 1 ? 's' : ''}</summary>
          <ul>
            {warnings.map((w, i) => <li key={i}>{w}</li>)}
          </ul>
        </details>
      )}

      <p className="preview-label">Preview (first {preview.length} rows)</p>
      <div className="table-scroll">
        <table className="preview-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Purchase History</th>
              <th>Segment</th>
            </tr>
          </thead>
          <tbody>
            {preview.map((row) => (
              <tr key={row.customer_id}>
                <td>{row.customer_id}</td>
                <td>{row.name}</td>
                <td>{row.email}</td>
                <td className="history-cell">{row.purchase_history}</td>
                <td>
                  <span
                    className="segment-badge"
                    style={{
                      background: SEGMENT_COLORS[row.segment] || '#f1f5f9',
                      color: SEGMENT_TEXT[row.segment] || '#334155',
                    }}
                  >
                    {row.segment}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
