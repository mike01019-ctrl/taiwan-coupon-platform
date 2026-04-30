-- =============================================
-- 台灣移工優惠券平台 - Supabase Schema
-- =============================================

-- 優惠券主表
CREATE TABLE IF NOT EXISTS coupons (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source          TEXT NOT NULL CHECK (source IN ('pxmart','carrefour','7eleven','ptt','dcard')),
  source_url      TEXT UNIQUE,
  category        TEXT NOT NULL CHECK (category IN ('food','shopping','transport','health','entertainment','telecom','other')),

  -- 原始中文
  original_zh     TEXT NOT NULL,
  title_zh        TEXT,

  -- 翻譯後內容
  title_id        TEXT,   -- 印尼語
  title_vi        TEXT,   -- 越南語
  title_th        TEXT,   -- 泰語
  desc_id         TEXT,
  desc_vi         TEXT,
  desc_th         TEXT,

  -- 優惠資訊
  discount_text   TEXT,
  discount_amount NUMERIC,
  store_name      TEXT,
  expires_at      TIMESTAMPTZ,

  -- 狀態
  is_active       BOOLEAN DEFAULT TRUE,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_coupons_category    ON coupons(category);
CREATE INDEX IF NOT EXISTS idx_coupons_expires_at  ON coupons(expires_at);
CREATE INDEX IF NOT EXISTS idx_coupons_is_active   ON coupons(is_active);
CREATE INDEX IF NOT EXISTS idx_coupons_source      ON coupons(source);
CREATE INDEX IF NOT EXISTS idx_coupons_created_at  ON coupons(created_at DESC);

-- 自動更新 updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER coupons_updated_at
  BEFORE UPDATE ON coupons
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- 自動下架過期優惠（可在 Supabase Cron 或爬蟲執行時呼叫）
CREATE OR REPLACE FUNCTION deactivate_expired_coupons()
RETURNS void AS $$
BEGIN
  UPDATE coupons
  SET is_active = FALSE
  WHERE expires_at < NOW()
    AND is_active = TRUE;
END;
$$ LANGUAGE plpgsql;

-- RLS：允許前端匿名讀取 is_active 的資料
ALTER TABLE coupons ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Public read active coupons"
  ON coupons FOR SELECT
  USING (is_active = TRUE);
