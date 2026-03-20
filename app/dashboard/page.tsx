'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'

interface Sermon {
  id: string
  title: string
  upload_date: string
  status: string
  theme: string | null
  summary: string | null
  pastor_name: string | null
}

const statusLabels: Record<string, string> = {
  pending: 'Pending',
  processing: 'Processing',
  review: 'Needs Review',
  approved: 'Approved',
  compiled: 'Compiled',
}

const statusColors: Record<string, string> = {
  pending: '#7a7060',
  processing: '#c4913a',
  review: '#9e4a3a',
  approved: '#4a7c59',
  compiled: '#4a7c59',
}

export default function DashboardPage() {
  const [sermons, setSermons] = useState<Sermon[]>([])
  const [filter, setFilter] = useState<string>('all')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    setLoading(true)
    setError(null)
    const url = filter === 'all'
      ? '/api/sermons'
      : `/api/sermons?status=${filter}`
    fetch(url)
      .then(r => r.json())
      .then(data => {
        setSermons(data.error ? [] : data)
        if (data.error) setError('Failed to load sermons')
        setLoading(false)
      })
      .catch(() => {
        setError('Failed to load sermons')
        setSermons([])
        setLoading(false)
      })
  }, [filter])

  return (
    <div className="container">
      <div className="header">
        <h1>Sermon Archive</h1>
        <p className="subtitle">Review and approve sermons for quarterly compilation</p>
      </div>

      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
        {['all', 'review', 'approved', 'pending', 'processing', 'compiled'].map(s => (
          <button key={s} onClick={() => setFilter(s)}
            style={{
              padding: '0.375rem 0.75rem',
              border: '1px solid var(--color-border)',
              borderRadius: '4px',
              background: filter === s ? 'var(--color-accent)' : 'var(--color-surface)',
              color: filter === s ? '#fff' : 'var(--color-text)',
              cursor: 'pointer',
              fontSize: '0.875rem',
            }}>
            {s === 'all' ? 'All' : statusLabels[s]}
          </button>
        ))}
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        {loading ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--color-text-muted)' }}>
            Loading sermons...
          </div>
        ) : error ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--color-error)' }}>
            {error}
          </div>
        ) : sermons.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--color-text-muted)' }}>
            No sermons found.
          </div>
        ) : (
          sermons.map(sermon => (
            <Link key={sermon.id} href={`/dashboard/sermons/${sermon.id}`}
              style={{ textDecoration: 'none', color: 'inherit' }}>
              <div style={{
                background: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
                borderRadius: '6px',
                padding: '1rem 1.25rem',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}>
                <div>
                  <div style={{ fontWeight: 'normal', fontSize: '1rem' }}>{sermon.title}</div>
                  <div style={{ color: 'var(--color-text-muted)', fontSize: '0.8rem', marginTop: '0.25rem' }}>
                    {new Date(sermon.upload_date).toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
                    {sermon.pastor_name ? ` · ${sermon.pastor_name}` : ''}
                  </div>
                  {sermon.theme && (
                    <div style={{ color: 'var(--color-accent)', fontSize: '0.8rem', marginTop: '0.25rem', fontStyle: 'italic' }}>
                      {sermon.theme}
                    </div>
                  )}
                </div>
                <span style={{
                  background: statusColors[sermon.status],
                  color: '#fff',
                  padding: '0.25rem 0.625rem',
                  borderRadius: '9999px',
                  fontSize: '0.75rem',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                }}>
                  {statusLabels[sermon.status]}
                </span>
              </div>
            </Link>
          ))
        )}
      </div>
    </div>
  )
}
