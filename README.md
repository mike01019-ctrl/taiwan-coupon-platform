# 台灣移工優惠券平台

幫助在台灣工作的外籍移工（印尼、越南、泰國）用母語查看台灣各大通路的優惠資訊。

每天凌晨自動爬取全聯、7-ELEVEN、家樂福、PTT、Dcard 的優惠，用 Claude AI 翻譯成三語，透過 PWA 網頁展示。

## 快速開始

### 1. 建立 Supabase 資料庫

1. 到 [supabase.com](https://supabase.com) 建立新專案
2. 在 SQL Editor 執行 `database/schema.sql`
3. 複製 Project URL 和 API Keys

### 2. 設定爬蟲環境變數

```bash
cd scraper
cp .env.example .env
# 填入 SUPABASE_URL, SUPABASE_SERVICE_KEY, ANTHROPIC_API_KEY
```

### 3. 安裝爬蟲依賴並測試

```bash
cd scraper
pip install -r requirements.txt
playwright install chromium
python main.py
```

### 4. 啟動前端

```bash
cd frontend
cp .env.local.example .env.local
# 填入 NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_ANON_KEY
npm install
npm run dev
```

前端預設在 http://localhost:3000

### 5. 部署

- **前端**：將 `frontend/` 目錄連結到 Vercel，設定環境變數
- **爬蟲排程**：將 Supabase Keys 和 ANTHROPIC_API_KEY 加入 GitHub Secrets，`scraper.yml` 每天 02:00 台灣時間自動執行

## 技術棧

| 層級 | 技術 |
|------|------|
| 前端 | Next.js 14 + TailwindCSS (PWA) |
| 資料庫 | Supabase (PostgreSQL + RLS) |
| 爬蟲 | Python + Playwright + BeautifulSoup4 |
| AI | Claude API (claude-sonnet-4-6) |
| 排程 | GitHub Actions Cron |
| 部署 | Vercel + GitHub Actions |

## 支援語言

- 🇮🇩 印尼語 (Bahasa Indonesia)
- 🇻🇳 越南語 (Tiếng Việt)
- 🇹🇭 泰語 (ภาษาไทย)

## 爬蟲來源

| 來源 | 方法 |
|------|------|
| 全聯 PXMart | Playwright |
| 7-ELEVEN | Playwright |
| 家樂福 Carrefour | Playwright |
| PTT (CVS / Lifeismoney / supermarket) | requests + BeautifulSoup |
| Dcard (lifeismoney / shopping) | httpx API |
