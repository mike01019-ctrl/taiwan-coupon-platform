'use client'
import type { Language } from '@/lib/supabase'

const LANGS: { code: Language; flag: string; label: string }[] = [
  { code: 'id', flag: '🇮🇩', label: 'Indonesia' },
  { code: 'vi', flag: '🇻🇳', label: 'Tiếng Việt' },
  { code: 'th', flag: '🇹🇭', label: 'ภาษาไทย' },
]

type Props = { lang: Language; onChange: (l: Language) => void }

export default function LanguageSwitcher({ lang, onChange }: Props) {
  return (
    <div className="flex gap-2">
      {LANGS.map((l) => (
        <button
          key={l.code}
          onClick={() => onChange(l.code)}
          className={`flex items-center gap-1 px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
            lang === l.code
              ? 'bg-green-600 text-white'
              : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-50'
          }`}
        >
          <span>{l.flag}</span>
          <span className="hidden sm:inline">{l.label}</span>
        </button>
      ))}
    </div>
  )
}
