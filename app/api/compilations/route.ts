// app/api/compilations/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { supabaseAdmin } from '@/lib/server/supabase'

export async function GET() {
  const { data, error } = await supabaseAdmin
    .from('compilations')
    .select('*')
    .order('created_at', { ascending: false })

  if (error) return NextResponse.json({ error }, { status: 500 })
  return NextResponse.json(data)
}

export async function POST(request: NextRequest) {
  const body = await request.json()
  const { type, quarter, year } = body

  if (!type || !['quarterly', 'annual'].includes(type)) {
    return NextResponse.json({ error: 'Invalid type' }, { status: 400 })
  }

  if (typeof year !== 'number' || year < 2000 || year > 2100) {
    return NextResponse.json({ error: 'Year must be between 2000 and 2100' }, { status: 400 })
  }

  const { data, error } = await supabaseAdmin
    .from('compilations')
    .insert({ type, quarter: quarter || null, year })
    .select()
    .single()

  if (error) return NextResponse.json({ error }, { status: 500 })
  return NextResponse.json(data)
}