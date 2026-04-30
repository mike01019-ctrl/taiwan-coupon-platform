'use client'
import { useState, useEffect, useCallback } from 'react'
import type { Coupon, Language, Category } from '@/lib/supabase'
import LanguageSwitcher from '@/components/LanguageSwitcher'
import CategoryFilter from '@/components/CategoryFilter'
import CouponCard from '@/components/CouponCard'

const PLACEHOLDER: Record<Language, string> = {
  id: 'Cari promo...',
  vi: 'Tìm kiếm...',
  th: 'ค้นหา...',
}

const TITLE: Record<Language, string> = {
  id: '🏷️ Promo Taiwan',
  vi: '🏷️ Khuyến mãi Đài Loan',
  th: '🏷️ โปรโมชั่นไต้หวัน',
}

const EMPTY: Record<Language, string> = {
  id: 'Tidak ada promo ditemukan.',
  vi: 'Không tìm thấy khuyến mãi.',
  th: 'ไม่พบโปรโมชั่น',
}

export default function Home() {
  const [lang, setLang] = useState<Language>('id')
  const [category, setCategory] = useState<Category>('all')
  const [search, setSearch] = useState('')
  const [coupons, setCoupons] = useState<Coupon[]>([])
  const [loading, setLoading] = useState(true)

  const fetchCoupons = useCallback(async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams()
      if (category !== 'all') params.set('category', category)
      if (search) params.set('search', search)
      const res = await fetch(`/api/coupons?${params}`)
      const data = await res.json()
      setCoupons(Array.isArray(data) ? data : [])
    } catch {
      setCoupons([])
    } finally {
      setLoading(false)
    }
  }, [category, search])

  useEffect(() => {
    const timer = setTimeout(fetchCoupons, 300)
    return () => clearTimeout(timer)
  }, [fetchCoupons])

  return (
    <div className="max-w-2xl mx-auto px-4 pb-10">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-gray-50 pt-4 pb-3 space-y-3">
        <div className="flex items-center justify-between">
          <h1 className="font-bold text-xl text-gray-900">{TITLE[lang]}</h1>
          <LanguageSwitcher lang={lang} onChange={setLang} />
        </div>

        {/* Search */}
        <input
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder={PLACEHOLDER[lang]}
          className="w-full rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-green-500"
        />

        {/* Category chips */}
        <CategoryFilter active={category} lang={lang} onChange={setCategory} />
      </header>

      {/* Coupon list */}
      <main className="mt-3 space-y-3">
        {loading ? (
          <div className="text-center py-12 text-gray-400">載入中...</div>
        ) : coupons.length === 0 ? (
          <div className="text-center py-12 text-gray-400">{EMPTY[lang]}</div>
        ) : (
          coupons.map((c) => <CouponCard key={c.id} coupon={c} lang={lang} />)
        )}
      </main>
    </div>
  )
}
