'use client'
import type { Category } from '@/lib/supabase'

const CATS: { code: Category; labelId: string; labelVi: string; labelTh: string; icon: string }[] = [
  { code: 'all',           labelId: 'Semua',      labelVi: 'Tất cả',    labelTh: 'ทั้งหมด',      icon: '🏷️' },
  { code: 'food',          labelId: 'Makanan',    labelVi: 'Ăn uống',   labelTh: 'อาหาร',        icon: '🍱' },
  { code: 'shopping',      labelId: 'Belanja',    labelVi: 'Mua sắm',   labelTh: 'ช้อปปิ้ง',    icon: '🛒' },
  { code: 'transport',     labelId: 'Transport',  labelVi: 'Đi lại',    labelTh: 'เดินทาง',      icon: '🚌' },
  { code: 'health',        labelId: 'Kesehatan',  labelVi: 'Sức khỏe',  labelTh: 'สุขภาพ',       icon: '💊' },
  { code: 'entertainment', labelId: 'Hiburan',    labelVi: 'Giải trí',  labelTh: 'บันเทิง',      icon: '🎮' },
  { code: 'telecom',       labelId: 'Telepon',    labelVi: 'Điện thoại',labelTh: 'โทรศัพท์',     icon: '📱' },
]

type Props = {
  active: Category
  lang: 'id' | 'vi' | 'th'
  onChange: (c: Category) => void
}

export default function CategoryFilter({ active, lang, onChange }: Props) {
  return (
    <div className="flex gap-2 overflow-x-auto pb-1 scrollbar-hide">
      {CATS.map((c) => {
        const label = lang === 'id' ? c.labelId : lang === 'vi' ? c.labelVi : c.labelTh
        return (
          <button
            key={c.code}
            onClick={() => onChange(c.code)}
            className={`flex items-center gap-1 px-3 py-1.5 rounded-full text-sm whitespace-nowrap transition-colors flex-shrink-0 ${
              active === c.code
                ? 'bg-green-600 text-white'
                : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-50'
            }`}
          >
            <span>{c.icon}</span>
            <span>{label}</span>
          </button>
        )
      })}
    </div>
  )
}
