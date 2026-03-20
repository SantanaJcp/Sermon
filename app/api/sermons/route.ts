import { NextRequest, NextResponse } from 'next/server'
import { supabaseAdmin } from '@/lib/server/supabase'

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url)
  const status = searchParams.get('status')
  const year = searchParams.get('year')

  let query = supabaseAdmin
    .from('sermons')
    .select('*')
    .order('upload_date', { ascending: false })

  if (status) query = query.eq('status', status)
  if (year) query = query.gte('upload_date', `${year}-01-01`).lt('upload_date', `${parseInt(year) + 1}-01-01`)

  const { data, error } = await query
  if (error) return NextResponse.json({ error }, { status: 500 })
  return NextResponse.json(data)
}
