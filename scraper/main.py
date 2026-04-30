#!/usr/bin/env python3
"""
台灣移工優惠券平台 - 爬蟲主入口
執行順序：
  1. 各爬蟲抓取原始文章
  2. Filter Agent 判斷是否為有效優惠
  3. Translation Agent 翻譯成三語
  4. 寫入 Supabase
  5. 下架過期優惠
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

# 確認必要環境變數
required_env = ["SUPABASE_URL", "SUPABASE_SERVICE_KEY", "GROQ_API_KEY"]
missing = [k for k in required_env if not os.environ.get(k)]
if missing:
    print(f"[ERROR] Missing env vars: {', '.join(missing)}")
    sys.exit(1)

from scrapers.ptt import PTTScraper
from scrapers.dcard import DcardScraper
from scrapers.pxmart import PXMartScraper
from scrapers.seven_eleven import SevenElevenScraper
from scrapers.carrefour import CarrefourScraper
from agents.filter_agent import filter_coupon
from agents.translation_agent import translate_coupon
from db.supabase_client import upsert_coupon, deactivate_expired, is_duplicate

# ── 設定 ────────────────────────────────────────────────
SCRAPERS = [
    PTTScraper(),           # Lifeismoney + CVS: community product deals
    # DcardScraper(),       # DISABLED: bot protection (CAPTCHA)
    SevenElevenScraper(),   # XML API: current event/deal data
    PXMartScraper(),        # /campaign/latest: active campaigns
    CarrefourScraper(),
]

stats = {
    "fetched": 0,
    "skipped_dup": 0,
    "skipped_invalid": 0,
    "translated": 0,
    "saved": 0,
    "errors": 0,
}

# ── 主流程 ───────────────────────────────────────────────
def process_post(post) -> bool:
    """處理單篇文章，回傳是否成功寫入"""

    # 1. 去重
    if post.source_url and is_duplicate(post.source_url):
        print(f"  [SKIP] Duplicate: {post.title[:40]}")
        stats["skipped_dup"] += 1
        return False

    # 2. Filter Agent
    print(f"  [FILTER] {post.title[:50]}")
    result = filter_coupon(post.title, post.content)

    if not result.get("is_valid"):
        print(f"  [INVALID] Not a coupon.")
        stats["skipped_invalid"] += 1
        return False

    print(f"  [VALID] category={result.get('category')} store={result.get('store_name')}")

    # 3. Translation Agent
    print(f"  [TRANSLATE] ...")
    translations = translate_coupon(post.title, post.content)
    if not translations:
        print(f"  [WARN] Translation failed, skipping.")
        stats["errors"] += 1
        return False

    stats["translated"] += 1

    # 4. 組合資料並寫入
    record = {
        "source": post.source,
        "source_url": post.source_url,
        "category": result.get("category", "other"),
        "original_zh": post.content[:2000],
        "title_zh": post.title,
        "store_name": result.get("store_name"),
        "discount_text": result.get("discount_text"),
        "expires_at": result.get("expires_at"),
        **translations,  # title_id/vi/th, desc_id/vi/th
    }

    saved = upsert_coupon(record)
    if saved:
        print(f"  [SAVED] id={saved.get('id','?')[:8]}")
        stats["saved"] += 1
        return True
    else:
        stats["errors"] += 1
        return False


def main():
    print("=" * 60)
    print("Taiwan Coupon Platform - Scraper Started")
    print("=" * 60)

    for scraper in SCRAPERS:
        print(f"\n[SCRAPER] Running: {scraper.name.upper()}")
        try:
            posts = scraper.fetch()
            stats["fetched"] += len(posts)
            print(f"[SCRAPER] {scraper.name}: {len(posts)} posts fetched")

            for post in posts:
                try:
                    process_post(post)
                except Exception as e:
                    print(f"  [ERROR] process_post: {e}")
                    stats["errors"] += 1

        except Exception as e:
            print(f"[ERROR] Scraper {scraper.name} failed: {e}")
            stats["errors"] += 1

    # 下架過期優惠
    print("\n[CLEANUP] Deactivating expired coupons...")
    deactivate_expired()

    # 結果摘要
    print("\n" + "=" * 60)
    print("SUMMARY")
    print(f"  Fetched:           {stats['fetched']}")
    print(f"  Skipped (dup):     {stats['skipped_dup']}")
    print(f"  Skipped (invalid): {stats['skipped_invalid']}")
    print(f"  Translated:        {stats['translated']}")
    print(f"  Saved to DB:       {stats['saved']}")
    print(f"  Errors:            {stats['errors']}")
    print("=" * 60)


if __name__ == "__main__":
    main()
