import { createClient, SupabaseClient } from '@supabase/supabase-js'

let _client: SupabaseClient | null = null

export function getSupabase(): SupabaseClient {
  if (!_client) {
    _client = createClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL!,
      process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
    )
  }
  return _client
}

export type Coupon = {
  id: string
  source: string
  source_url: string | null
  category: string
  title_zh: string | null
  title_id: string | null
  title_vi: string | null
  title_th: string | null
  desc_id: string | null
  desc_vi: string | null
  desc_th: string | null
  discount_text: string | null
  store_name: string | null
  expires_at: string | null
  is_active: boolean
  created_at: string
}

export type Language = 'id' | 'vi' | 'th'
export type Category = 'all' | 'food' | 'shopping' | 'transport' | 'health' | 'entertainment' | 'telecom' | 'other'
