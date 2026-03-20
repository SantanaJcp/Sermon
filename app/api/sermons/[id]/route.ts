import { NextRequest, NextResponse } from 'next/server'
import { supabaseAdmin } from '@/lib/server/supabase'

// TODO: Add authentication/authorization check before allowing access to sermons

export async function GET(
  _request: NextRequest,
  { params }: { params: { id: string } }
) {
  const { data, error } = await supabaseAdmin
    .from('sermons')
    .select('*')
    .eq('id', params.id)
    .single()

  if (error) {
    console.error('Supabase error in GET /api/sermons/[id]:', error)
    return NextResponse.json({ error }, { status: 404 })
  }
  return NextResponse.json(data)
}

export async function PATCH(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  const body = await request.json()
  const { data, error } = await supabaseAdmin
    .from('sermons')
    .update(body)
    .eq('id', params.id)
    .select()
    .single()

  if (error) {
    console.error('Supabase error in PATCH /api/sermons/[id]:', error)
    return NextResponse.json({ error }, { status: 400 })
  }
  return NextResponse.json(data)
}
