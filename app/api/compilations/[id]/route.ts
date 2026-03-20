// app/api/compilations/[id]/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { supabaseAdmin } from '@/lib/server/supabase'

export async function GET(
  _request: NextRequest,
  { params }: { params: { id: string } }
) {
  const { data, error } = await supabaseAdmin
    .from('compilations')
    .select('*')
    .eq('id', params.id)
    .single()

  if (error) return NextResponse.json({ error }, { status: 404 })
  return NextResponse.json(data)
}