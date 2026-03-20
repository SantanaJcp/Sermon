// app/dashboard/compilations/page.tsx
'use client'
import { useEffect, useState } from 'react'

interface Compilation {
  id: string
  type: 'quarterly' | 'annual'
  quarter: number | null
  year: number
  status: string
  pdf_url: string | null
}

export default function CompilationsPage() {
  const [comps, setComps] = useState<Compilation[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [compilingId, setCompilingId] = useState<string | null>(null)

  useEffect(() => {
    fetch('/api/compilations')
      .then(r => r.json())
      .then(data => { setComps(data); setLoading(false) })
      .catch(e => { setError('Failed to load'); setLoading(false) })
  }, [])

  async function createCompilation(type: 'quarterly' | 'annual', quarter?: number, year = new Date().getFullYear()) {
    try {
      const res = await fetch('/api/compilations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ type, quarter, year }),
      })
      const newComp = await res.json()
      setComps(c => [...c, newComp])
    } catch (e) {
      setError('Failed to create compilation')
    }
  }

  async function triggerCompile(id: string) {
    setCompilingId(id)
    try {
      await fetch(`/api/compilations/${id}/compile`, { method: 'POST' })
    } catch (e) {
      setError('Failed to trigger compilation')
    } finally {
      setCompilingId(null)
    }
  }

  if (loading) return <div className="container">Loading...</div>
  if (error) return <div className="container" style={{ color: 'var(--color-error)' }}>{error}</div>

  return (
    <div className="container">
      <div className="header">
        <h1>Compilations</h1>
        <p className="subtitle">Assemble approved sermons into quarterly and annual books</p>
      </div>

      <div style={{ marginBottom: '2rem' }}>
        <h2 style={{ fontSize: '1rem', fontWeight: 'normal', marginBottom: '0.75rem' }}>Create New</h2>
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          {[1, 2, 3, 4].map(q => (
            <button key={q} onClick={() => createCompilation('quarterly', q)} style={{ padding: '0.5rem 1rem', border: '1px solid var(--color-border)', borderRadius: '4px', background: 'var(--color-surface)', cursor: 'pointer' }}>
              Q{q} Quarterly
            </button>
          ))}
          <button onClick={() => createCompilation('annual')} style={{ padding: '0.5rem 1rem', border: '1px solid var(--color-accent)', borderRadius: '4px', background: 'var(--color-accent)', color: '#fff', cursor: 'pointer' }}>
            Annual
          </button>
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        {comps.map(c => (
          <div key={c.id} style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)', borderRadius: '6px', padding: '1rem 1.25rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <div style={{ fontWeight: 'normal' }}>
                {c.type === 'quarterly' ? `Q${c.quarter}` : 'Annual'} {c.year}
              </div>
              <div style={{ color: 'var(--color-text-muted)', fontSize: '0.8rem' }}>Status: {c.status}</div>
            </div>
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              {c.pdf_url && (
                <a href={c.pdf_url} target="_blank" rel="noopener noreferrer" style={{ padding: '0.5rem 1rem', border: '1px solid var(--color-border)', borderRadius: '4px', textDecoration: 'none', color: 'var(--color-text)', fontSize: '0.875rem' }}>
                  View PDF
                </a>
              )}
              {c.status === 'draft' && (
                <button onClick={() => triggerCompile(c.id)} disabled={compilingId === c.id} style={{ padding: '0.5rem 1rem', border: 'none', borderRadius: '4px', background: 'var(--color-success)', color: '#fff', cursor: compilingId === c.id ? 'not-allowed' : 'pointer', fontSize: '0.875rem', opacity: compilingId === c.id ? 0.6 : 1 }}>
                  {compilingId === c.id ? 'Compiling...' : 'Compile'}
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}