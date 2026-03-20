import { NextRequest, NextResponse } from 'next/server'
import { supabaseAdmin } from '@/lib/server/supabase'

// TODO: Add authentication/authorization check before allowing access to sermons

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url)
  const status = searchParams.get('status')
  const year = searchParams.get('year')

  let query = supabaseAdmin
    .from('sermons')
    .select('*')
    .order('upload_date', { ascending: false })

  if (status) query = query.eq('status', status)
  if (year) {
    const yearNum = parseInt(year, 10)
    if (isNaN(yearNum)) {
      return NextResponse.json({ error: 'Invalid year parameter' }, { status: 400 })
    }
    query = query.gte('upload_date', `${year}-01-01`).lt('upload_date', `${yearNum + 1}-01-01`)
  }

  const { data, error } = await query
  if (error) {
    console.error('Supabase error in GET /api/sermons:', error)
    return NextResponse.json({ error }, { status: 500 })
  }
  return NextResponse.json(data)
}
