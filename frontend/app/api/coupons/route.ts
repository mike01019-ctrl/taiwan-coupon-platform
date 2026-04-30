import { NextRequest, NextResponse } from 'next/server'
import { getSupabase } from '@/lib/supabase'

export async function GET(req: NextRequest) {
  const { searchParams } = req.nextUrl
  const category = searchParams.get('category') || 'all'
  const search = searchParams.get('search') || ''

  let query = getSupabase()
    .from('coupons')
    .select('*')
    .eq('is_active', true)
    .order('expires_at', { ascending: true, nullsFirst: false })
    .limit(100)

  if (category !== 'all') {
    query = query.eq('category', category)
  }

  if (search) {
    query = query.or(
      `title_zh.ilike.%${search}%,store_name.ilike.%${search}%,discount_text.ilike.%${search}%`
    )
  }

  const { data, error } = await query

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 })
  }

  return NextResponse.json(data)
}
