'use client'
import { useState } from 'react'
import type { Coupon, Language } from '@/lib/supabase'

const SOURCE_LABEL: Record<string, string> = {
  pxmart: '全聯',
  carrefour: '家樂福',
  '7eleven': '7-ELEVEN',
  ptt: 'PTT',
  dcard: 'Dcard',
}

const CAT_COLORS: Record<string, string> = {
  food: 'bg-orange-100 text-orange-700',
  shopping: 'bg-blue-100 text-blue-700',
  transport: 'bg-purple-100 text-purple-700',
  health: 'bg-red-100 text-red-700',
  entertainment: 'bg-pink-100 text-pink-700',
  telecom: 'bg-cyan-100 text-cyan-700',
  other: 'bg-gray-100 text-gray-600',
}

function formatExpiry(dateStr: string | null, lang: Language): string {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const dd = String(d.getDate()).padStart(2, '0')
  const mm = String(d.getMonth() + 1).padStart(2, '0')
  const yyyy = d.getFullYear()
  return `${dd}/${mm}/${yyyy}`
}

function isExpiringSoon(dateStr: string | null): boolean {
  if (!dateStr) return false
  const diff = new Date(dateStr).getTime() - Date.now()
  return diff > 0 && diff < 3 * 24 * 60 * 60 * 1000
}

type Props = { coupon: Coupon; lang: Language }

export default function CouponCard({ coupon, lang }: Props) {
  const [expanded, setExpanded] = useState(false)

  const title = coupon[`title_${lang}`] || coupon.title_zh || '—'
  const desc = coupon[`desc_${lang}`] as string | null

  return (
    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
      <div className="p-4">
        {/* Header row */}
        <div className="flex items-start justify-between gap-2 mb-2">
          <div className="flex gap-1.5 flex-wrap">
            <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-green-100 text-green-700">
              {SOURCE_LABEL[coupon.source] ?? coupon.source}
            </span>
            <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${CAT_COLORS[coupon.category] ?? CAT_COLORS.other}`}>
              {coupon.category}
            </span>
          </div>
          {coupon.expires_at && (
            <span className={`text-xs shrink-0 ${isExpiringSoon(coupon.expires_at) ? 'text-red-500 font-semibold' : 'text-gray-400'}`}>
              ⏰ {formatExpiry(coupon.expires_at, lang)}
            </span>
          )}
        </div>

        {/* Title */}
        <h2 className="font-semibold text-gray-900 leading-snug mb-1">{title}</h2>

        {/* Discount badge */}
        {coupon.discount_text && (
          <p className="text-green-600 font-bold text-sm mb-1">{coupon.discount_text}</p>
        )}

        {/* Store */}
        {coupon.store_name && (
          <p className="text-gray-500 text-xs">{coupon.store_name}</p>
        )}

        {/* Expand button */}
        <button
          onClick={() => setExpanded(!expanded)}
          className="mt-2 text-xs text-green-600 hover:underline"
        >
          {expanded ? '▲ 收起' : '▼ 查看詳情'}
        </button>
      </div>

      {/* Expanded content */}
      {expanded && (
        <div className="border-t border-gray-100 px-4 py-3 bg-gray-50">
          {desc && <p className="text-sm text-gray-700 mb-2">{desc}</p>}
          {coupon.source_url && (
            <a
              href={coupon.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-blue-600 hover:underline"
            >
              原始連結 →
            </a>
          )}
        </div>
      )}
    </div>
  )
}
