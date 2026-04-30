# 台灣移工優惠券平台 CLAUDE.md

## 專案目標

幫助在台灣的外籍移工（印尼、越南、泰國）找到並使用中文優惠券。
系統每天自動爬取台灣各大通路的優惠資訊，用 Claude AI 翻譯成母語，透過網頁展示。

---

## 技術棧

| 層級 | 技術 | 說明 |
|------|------|------|
| 前端 | Next.js 14 (App Router) + TailwindCSS | PWA，支援手機 |
| 資料庫 | Supabase (PostgreSQL) | 存優惠券 + 翻譯 |
| 爬蟲 | Python 3.11 + Playwright + BeautifulSoup4 | 動態/靜態頁面 |
| AI 翻譯 | Claude API (claude-sonnet-4-6) | 翻譯 + 分類 + 過濾 |
| 排程 | GitHub Actions Cron | 每天凌晨 02:00 觸發 |
| 部署 | Vercel (前端) + GitHub Actions (爬蟲) | |

---

## 目錄結構

```
taiwan-coupon-platform/
├── CLAUDE.md                    # 本文件
├── README.md
├── .env.example
│
├── frontend/                    # Next.js 前端
│   ├── app/
│   │   ├── page.tsx             # 首頁（優惠券列表）
│   │   ├── layout.tsx
│   │   └── api/
│   │       └── coupons/
│   │           └── route.ts     # API endpoint
│   ├── components/
│   │   ├── CouponCard.tsx
│   │   ├── CategoryFilter.tsx
│   │   └── LanguageSwitcher.tsx
│   ├── lib/
│   │   └── supabase.ts
│   ├── public/
│   ├── package.json
│   └── tailwind.config.js
│
├── scraper/                     # Python 爬蟲
│   ├── main.py                  # 爬蟲入口（GitHub Actions 執行這個）
│   ├── requirements.txt
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── filter_agent.py      # Agent 1: 判斷是否為有效優惠
│   │   └── translation_agent.py # Agent 2: 翻譯成三語
│   ├── scrapers/
│   │   ├── __init__.py
│   │   ├── base.py              # 爬蟲基底類別
│   │   ├── pxmart.py            # 全聯福利中心
│   │   ├── carrefour.py         # 家樂福
│   │   ├── seven_eleven.py      # 7-ELEVEN
│   │   ├── ptt.py               # PTT 看板
│   │   └── dcard.py             # Dcard 論壇
│   └── db/
│       ├── __init__.py
│       └── supabase_client.py   # 寫入資料庫
│
├── database/
│   └── schema.sql               # Supabase 資料庫 schema
│
└── .github/
    └── workflows/
        └── scraper.yml          # GitHub Actions 排程
```

---

## 資料庫 Schema

```sql
-- 優惠券主表
CREATE TABLE coupons (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source        TEXT NOT NULL,        -- 'pxmart' | 'carrefour' | '7eleven' | 'ptt' | 'dcard'
  source_url    TEXT,                 -- 原始文章連結
  category      TEXT NOT NULL,        -- 'food' | 'shopping' | 'transport' | 'health' | 'entertainment' | 'telecom'
  original_zh   TEXT NOT NULL,        -- 原始中文內容
  title_zh      TEXT,                 -- 中文標題
  title_id      TEXT,                 -- 印尼語標題
  title_vi      TEXT,                 -- 越南語標題
  title_th      TEXT,                 -- 泰語標題
  desc_id       TEXT,                 -- 印尼語說明
  desc_vi       TEXT,                 -- 越南語說明
  desc_th       TEXT,                 -- 泰語說明
  discount_text TEXT,                 -- 折扣描述 e.g. "NT$100 off" / "Buy 2 Get 1"
  discount_amount NUMERIC,            -- 折扣金額（純數字，方便排序）
  store_name    TEXT,                 -- 店名（不翻譯）
  expires_at    TIMESTAMPTZ,          -- 到期日
  is_active     BOOLEAN DEFAULT TRUE, -- 是否顯示
  created_at    TIMESTAMPTZ DEFAULT NOW(),
  updated_at    TIMESTAMPTZ DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_coupons_category ON coupons(category);
CREATE INDEX idx_coupons_expires_at ON coupons(expires_at);
CREATE INDEX idx_coupons_is_active ON coupons(is_active);
CREATE INDEX idx_coupons_source ON coupons(source);
```

---

## AI Agents 定義

### Agent 1 — Filter Agent (`scraper/agents/filter_agent.py`)

**職責**：判斷爬到的文章是否包含真實有效的優惠券資訊

**System Prompt**:
```
你是優惠券篩選專家。判斷輸入的文章標題和內文是否包含「具體的商品折扣或優惠活動」。

判斷標準：
- ✅ 有效：有具體折扣金額、買N送M、特定商品特價、限時優惠
- ❌ 無效：純心得文、問答、廣告、已過期、無具體金額

回傳格式（只回傳 JSON，不要其他文字）：
{
  "is_valid": true/false,
  "category": "food|shopping|transport|health|entertainment|telecom",
  "store_name": "店名（找不到填null）",
  "discount_text": "折扣描述（找不到填null）",
  "expires_at": "YYYY-MM-DD（找不到填null）"
}
```

### Agent 2 — Translation Agent (`scraper/agents/translation_agent.py`)

**職責**：將中文優惠券翻譯成印尼語、越南語、泰語

**System Prompt**:
```
你是台灣在地優惠券翻譯專家，服務對象是在台灣工作的外籍移工。

翻譯規則：
1. 店名保持原文不翻（7-ELEVEN、全聯、家樂福、PX Mart）
2. 金額格式保持不變（NT$100、100元）
3. 日期轉成 DD/MM/YYYY 格式
4. 用語要口語化，符合移工的日常用語
5. 不要翻譯品牌名稱（可樂、統一、光泉 → 保持中文或加括號注音）

回傳格式（只回傳 JSON，不要其他文字）：
{
  "title_id": "印尼語標題",
  "title_vi": "越南語標題",
  "title_th": "泰語標題",
  "desc_id": "印尼語說明（50字內）",
  "desc_vi": "越南語說明（50字內）",
  "desc_th": "泰語說明（50字內）"
}
```

---

## 爬蟲來源說明

### 優先順序（由高到低）

1. **全聯官網** (`pxmart.py`)
   - URL: `https://www.pxmart.com.tw/event/`
   - 方法: Playwright（動態頁面）
   - 頻率: 每天一次

2. **7-ELEVEN** (`seven_eleven.py`)
   - URL: `https://www.7-11.com.tw/event/`
   - 方法: Playwright
   - 頻率: 每天一次

3. **PTT 超商版** (`ptt.py`)
   - URL: `https://www.ptt.cc/bbs/CVS/index.html`
   - 方法: requests + BeautifulSoup（帶 over18 cookie）
   - 版面: CVS, Lifeismoney, supermarket

4. **Dcard 省錢版** (`dcard.py`)
   - URL: `https://www.dcard.tw/service/api/v2/posts?forumAlias=lifeismoney`
   - 方法: httpx（打非官方 API）
   - 論壇: lifeismoney, shopping

5. **家樂福** (`carrefour.py`)
   - URL: `https://www.carrefour.com.tw/`
   - 方法: Playwright

---

## 前端頁面需求

### 首頁 (`/`)
- 語言切換器（頂部）：印尼語 🇮🇩 / 越南語 🇻🇳 / 泰語 🇹🇭
- 分類篩選 chip：全部 / 食 / 衣 / 住 / 行 / 育樂
- 優惠券卡片列表（依 expires_at 排序，快到期的優先）
- 搜尋框（即時篩選）

### 優惠券卡片元件
- 顯示：店名、翻譯後的標題、折扣金額、到期日
- 顯示：分類標籤、來源標籤
- 點擊展開：顯示完整說明 + 原始連結

### PWA 設定
- manifest.json
- 支援 Add to Home Screen

---

## 環境變數

```env
# .env.local (前端)
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_ANON_KEY=

# .env (爬蟲)
SUPABASE_URL=
SUPABASE_SERVICE_KEY=
ANTHROPIC_API_KEY=
```

---

## GitHub Actions Workflow

```yaml
# 每天凌晨 02:00 UTC+8 = 18:00 UTC 執行
schedule:
  - cron: '0 18 * * *'

steps:
  1. checkout
  2. setup python
  3. install requirements
  4. install playwright browsers
  5. run scraper/main.py
  6. 爬蟲自動寫入 Supabase
```

---

## 開發順序（依此順序實作）

- [x] Step 0: 建立專案結構 + CLAUDE.md
- [ ] Step 1: 建立資料庫 schema (database/schema.sql)
- [ ] Step 2: 實作 PTT 爬蟲（最簡單，驗證 pipeline）
- [ ] Step 3: 實作 Filter Agent
- [ ] Step 4: 實作 Translation Agent
- [ ] Step 5: 實作 Dcard 爬蟲
- [ ] Step 6: 實作全聯 + 7-ELEVEN 爬蟲（Playwright）
- [ ] Step 7: main.py 串接所有爬蟲
- [ ] Step 8: Next.js 前端
- [ ] Step 9: GitHub Actions 排程
- [ ] Step 10: 部署 Vercel

---

## 重要原則

1. **爬蟲要有 retry 機制**：每個 HTTP 請求最多重試 3 次
2. **去重邏輯**：寫入前先檢查 source_url 是否已存在
3. **過期自動下架**：每次爬蟲執行時，把 expires_at < now() 的設為 is_active = false
4. **Rate limit**：Dcard API 每次請求間隔 1 秒，PTT 間隔 0.5 秒
5. **錯誤不中斷**：單一爬蟲失敗不影響其他爬蟲繼續執行
6. **Log 清楚**：每個步驟都要有 print/logging 輸出，方便 GitHub Actions debug
