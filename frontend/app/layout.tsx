import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Taiwan Coupon 台灣優惠券',
  description: 'Coupon deals for migrant workers in Taiwan — 印尼語・越南語・泰語',
  manifest: '/manifest.json',
  themeColor: '#16a34a',
  viewport: { width: 'device-width', initialScale: 1 },
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-TW">
      <head>
        <link rel="manifest" href="/manifest.json" />
        <meta name="apple-mobile-web-app-capable" content="yes" />
        <meta name="apple-mobile-web-app-status-bar-style" content="default" />
      </head>
      <body className="bg-gray-50 min-h-screen">{children}</body>
    </html>
  )
}
