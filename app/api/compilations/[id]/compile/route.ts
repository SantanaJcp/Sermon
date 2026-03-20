// app/api/compilations/[id]/compile/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { supabaseAdmin } from '@/lib/server/supabase'

export async function POST(
  _request: NextRequest,
  { params }: { params: { id: string } }
) {
  const { data: compilation, error: fetchError } = await supabaseAdmin
    .from('compilations')
    .select('*')
    .eq('id', params.id)
    .single()

  if (fetchError || !compilation) {
    return NextResponse.json({ error: 'Compilation not found' }, { status: 404 })
  }

  const quarter = compilation.quarter
  const year = compilation.year
  const startMonth = quarter ? (quarter - 1) * 3 + 1 : 1
  const endMonth = quarter ? quarter * 3 + 1 : 13
  const startDate = `${year}-${String(startMonth).padStart(2, '0')}-01`
  const endDate = quarter && endMonth <= 12 ? `${year}-${String(endMonth).padStart(2, '0')}-01` : `${year + 1}-01-01`

  const { data: approvedSermons } = await supabaseAdmin
    .from('sermons')
    .select('id')
    .eq('status', 'approved')
    .gte('upload_date', startDate)
    .lt('upload_date', endDate)

  if (approvedSermons && approvedSermons.length > 0) {
    const { data: existing } = await supabaseAdmin
      .from('compilation_sermons')
      .select('sermon_id')
      .eq('compilation_id', params.id)

    const existingIds = new Set((existing || []).map((e: { sermon_id: string }) => e.sermon_id))
    const newSermons = approvedSermons.filter((s: { id: string }) => !existingIds.has(s.id))

    if (newSermons.length > 0) {
      const rows = newSermons.map((s: { id: string }, i: number) => ({
        compilation_id: params.id,
        sermon_id: s.id,
        order_index: i,
      }))
      await supabaseAdmin.from('compilation_sermons').insert(rows)
      await supabaseAdmin.from('sermons').update({ status: 'compiled' }).in('id', newSermons.map((s: { id: string }) => s.id))
    }
  }

  await supabaseAdmin.from('compilations').update({ status: 'compiling' }).eq('id', params.id)

  const baseUrl = process.env.NEXT_PUBLIC_APP_URL || 'http://localhost:3000'
  try {
    await fetch(`${baseUrl}/api/workers/compile`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ compilation_id: params.id, book_type: compilation.type }),
    })
  } catch (e) {
    console.error('Worker call failed:', e)
  }

  return NextResponse.json({ success: true, compilation_id: params.id })
}