'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'

interface Sermon {
  id: string
  title: string
  upload_date: string
  status: string
  theme: string | null
  summary: string | null
  quotes: string[] | null
  transcript: string | null
  art_source_url: string | null
  pastor_name: string | null
}

export default function SermonReviewPage() {
  const { id } = useParams()
  const router = useRouter()
  const [sermon, setSermon] = useState<Sermon | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [editing, setEditing] = useState(false)
  const [form, setForm] = useState({ theme: '', summary: '', quotes: '', artUrl: '' })

  useEffect(() => {
    fetch(`/api/sermons/${id}`)
      .then(r => r.json())
      .then(s => {
        if (s.error) {
          setError('Failed to load sermon')
          setLoading(false)
          return
        }
        setSermon(s)
        setForm({
          theme: s.theme || '',
          summary: s.summary || '',
          quotes: (s.quotes || []).join('\n'),
          artUrl: s.art_source_url || '',
        })
        setLoading(false)
      })
      .catch(() => {
        setError('Failed to load sermon')
        setLoading(false)
      })
  }, [id])

  async function handleAction(action: 'approve' | 'reject' | 'skip') {
    if (editing) {
      // Save edits first
      const patchRes = await fetch(`/api/sermons/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          theme: form.theme,
          summary: form.summary,
          quotes: form.quotes.split('\n').filter(q => q.trim()),
          art_source_url: form.artUrl || null,
        }),
      })
      if (!patchRes.ok) {
        setError('Failed to save changes')
        return
      }
    }

    const reviewRes = await fetch(`/api/review/${action}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sermon_id: id }),
    })
    if (!reviewRes.ok) {
      setError('Failed to submit review action')
      return
    }
    router.push('/dashboard')
  }

  if (!sermon) return (
    <div className="container" style={{ textAlign: 'center', padding: '3rem', color: 'var(--color-text-muted)' }}>
      {loading ? 'Loading...' : error || 'Sermon not found'}
    </div>
  )

  return (
    <div className="container">
      <div className="header">
        <h1>{sermon.title}</h1>
        <p className="subtitle">
          {new Date(sermon.upload_date).toLocaleDateString()} · {sermon.pastor_name || 'Unknown Pastor'}
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
        <div>
          <div style={{ marginBottom: '1.5rem' }}>
            <label style={{ display: 'block', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--color-text-muted)', marginBottom: '0.375rem' }}>
              Theme
            </label>
            {editing ? (
              <input value={form.theme} onChange={e => setForm(f => ({ ...f, theme: e.target.value }))}
                style={{ width: '100%', padding: '0.5rem', border: '1px solid var(--color-border)', borderRadius: '4px', fontFamily: 'inherit', fontSize: '1rem' }} />
            ) : (
              <p style={{ fontSize: '1.125rem', fontStyle: 'italic' }}>{sermon.theme || '—'}</p>
            )}
          </div>

          <div style={{ marginBottom: '1.5rem' }}>
            <label style={{ display: 'block', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--color-text-muted)', marginBottom: '0.375rem' }}>
              Summary
            </label>
            {editing ? (
              <textarea value={form.summary} onChange={e => setForm(f => ({ ...f, summary: e.target.value }))}
                rows={6} style={{ width: '100%', padding: '0.5rem', border: '1px solid var(--color-border)', borderRadius: '4px', fontFamily: 'inherit', fontSize: '1rem' }} />
            ) : (
              <p style={{ whiteSpace: 'pre-wrap' }}>{sermon.summary || '—'}</p>
            )}
          </div>

          <div style={{ marginBottom: '1.5rem' }}>
            <label style={{ display: 'block', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--color-text-muted)', marginBottom: '0.375rem' }}>
              Key Quotes (one per line)
            </label>
            {editing ? (
              <textarea value={form.quotes} onChange={e => setForm(f => ({ ...f, quotes: e.target.value }))}
                rows={4} style={{ width: '100%', padding: '0.5rem', border: '1px solid var(--color-border)', borderRadius: '4px', fontFamily: 'inherit', fontSize: '1rem' }} />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {(sermon.quotes || []).map((q, i) => (
                  <blockquote key={i} style={{ borderLeft: '3px solid var(--color-accent-light)', paddingLeft: '0.75rem', fontStyle: 'italic', color: 'var(--color-text-muted)' }}>{q}</blockquote>
                ))}
              </div>
            )}
          </div>

          <div style={{ display: 'flex', gap: '0.75rem', marginTop: '2rem' }}>
            <button onClick={() => editing ? setEditing(false) : setEditing(true)}
              style={{ padding: '0.5rem 1rem', border: '1px solid var(--color-border)', borderRadius: '4px', background: 'var(--color-surface)', cursor: 'pointer' }}>
              {editing ? 'Cancel' : 'Edit'}
            </button>
            <button onClick={() => handleAction('reject')}
              style={{ padding: '0.5rem 1rem', border: '1px solid var(--color-error)', borderRadius: '4px', background: 'var(--color-surface)', color: 'var(--color-error)', cursor: 'pointer' }}>
              Request Changes
            </button>
            <button onClick={() => handleAction('skip')}
              style={{ padding: '0.5rem 1rem', border: '1px solid var(--color-border)', borderRadius: '4px', background: 'var(--color-surface)', cursor: 'pointer' }}>
              Skip for Now
            </button>
            <button onClick={() => handleAction('approve')}
              style={{ padding: '0.5rem 1.5rem', border: 'none', borderRadius: '4px', background: 'var(--color-success)', color: '#fff', cursor: 'pointer', fontWeight: 'bold' }}>
              Approve ✓
            </button>
          </div>
        </div>

        <div>
          {sermon.art_source_url && (
            <div>
              <label style={{ display: 'block', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--color-text-muted)', marginBottom: '0.375rem' }}>
                Sermon Artwork
              </label>
              <img src={sermon.art_source_url} alt="Sermon artwork" style={{ maxWidth: '100%', borderRadius: '6px', border: '1px solid var(--color-border)' }} />
            </div>
          )}
          {sermon.transcript && (
            <div style={{ marginTop: '1.5rem' }}>
              <label style={{ display: 'block', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--color-text-muted)', marginBottom: '0.375rem' }}>
                Transcript (for reference)
              </label>
              <div style={{ fontSize: '0.8rem', maxHeight: '300px', overflowY: 'auto', background: 'var(--color-surface)', border: '1px solid var(--color-border)', borderRadius: '4px', padding: '0.75rem', fontFamily: 'monospace' }}>
                {sermon.transcript}
              </div>
            </div>
          )}

          <div style={{ marginTop: '1.5rem' }}>
            <label style={{ display: 'block', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--color-text-muted)', marginBottom: '0.375rem' }}>
              Artwork URL
            </label>
            {editing ? (
              <input
                value={form.artUrl || sermon.art_source_url || ''}
                onChange={e => setForm(f => ({ ...f, artUrl: e.target.value }))}
                placeholder="https://..."
                style={{ width: '100%', padding: '0.5rem', border: '1px solid var(--color-border)', borderRadius: '4px', fontFamily: 'inherit', fontSize: '1rem' }}
              />
            ) : (
              <p style={{ color: 'var(--color-text-muted)', fontSize: '0.875rem' }}>
                {sermon.art_source_url || 'No artwork linked — paste a URL and save'}
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
