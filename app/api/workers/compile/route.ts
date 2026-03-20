// app/api/workers/compile/route.ts
import { NextRequest, NextResponse } from 'next/server'

export async function POST(request: NextRequest) {
  const { compilation_id, book_type } = await request.json()

  if (!compilation_id || !book_type) {
    return NextResponse.json({ error: 'Missing compilation_id or book_type' }, { status: 400 })
  }

  const baseUrl = process.env.NEXT_PUBLIC_APP_URL || 'http://localhost:3000'

  if (baseUrl.includes('localhost')) {
    const devWorkerUrl = 'http://localhost:5001/compile'
    try {
      const resp = await fetch(devWorkerUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ compilation_id, book_type }),
      })
      if (!resp.ok) {
        const errorText = await resp.text()
        return NextResponse.json({ error: `Worker error: ${errorText}` }, { status: resp.status })
      }
      const result = await resp.json()
      return NextResponse.json({ success: true, ...result })
    } catch (e) {
      return NextResponse.json({ error: 'Dev worker unavailable. Start: python workers/pdf_compiler.py --dev' }, { status: 503 })
    }
  } else {
    return NextResponse.json({ error: 'Configure pg_boss or Supabase Edge Function to handle compilation in production' }, { status: 501 })
  }
}