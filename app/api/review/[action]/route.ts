import { NextRequest, NextResponse } from 'next/server'
import { supabaseAdmin } from '@/lib/server/supabase'

// TODO: Add authentication/authorization check before allowing review actions

export async function POST(
  request: NextRequest,
  { params }: { params: { action: string } }
) {
  const body = await request.json()
  const { sermon_id } = body

  const action = params.action  // 'approve' | 'reject' | 'skip'

  if (!sermon_id || !['approve', 'reject', 'skip'].includes(action)) {
    return NextResponse.json({ error: 'Invalid request' }, { status: 400 })
  }

  let update_data: Record<string, unknown> = {}
  if (action === 'approve') update_data = { status: 'approved' }
  if (action === 'reject') update_data = { status: 'pending' }
  if (action === 'skip') update_data = { status: 'review' }

  const { data, error } = await supabaseAdmin
    .from('sermons')
    .update(update_data)
    .eq('id', sermon_id)
    .select()
    .single()

  if (error) {
    console.error('Supabase error in POST /api/review/[action]:', error)
    return NextResponse.json({ error }, { status: 500 })
  }
  return NextResponse.json({ success: true, sermon: data })
}
