#!/usr/bin/env python3
"""快速測試：只跑 PTT，找到第一筆有效優惠就停止。"""
import os, sys
from dotenv import load_dotenv
load_dotenv()

required = ["SUPABASE_URL", "SUPABASE_SERVICE_KEY", "GROQ_API_KEY"]
missing = [k for k in required if not os.environ.get(k)]
if missing:
    print(f"[ERROR] Missing: {', '.join(missing)}")
    sys.exit(1)

from scrapers.ptt import PTTScraper
from agents.filter_agent import filter_coupon
from agents.translation_agent import translate_coupon
from db.supabase_client import upsert_coupon, is_duplicate

scraper = PTTScraper()
print("[PTT] Fetching posts...")
posts = scraper.fetch()
print(f"[PTT] {len(posts)} posts fetched\n")

saved = 0
for post in posts:
    if is_duplicate(post.source_url):
        print(f"  [SKIP] dup: {post.title[:40]}")
        continue

    print(f"  [FILTER] {post.title[:50]}")
    result = filter_coupon(post.title, post.content)
    if not result.get("is_valid"):
        print(f"  [INVALID] skip")
        continue

    print(f"  [VALID] category={result.get('category')} store={result.get('store_name')}")
    print(f"  [TRANSLATE] ...")
    trans = translate_coupon(post.title, post.content)
    if not trans:
        print("  [WARN] translation failed")
        continue

    record = {
        "source": post.source,
        "source_url": post.source_url,
        "category": result.get("category", "other"),
        "original_zh": post.content[:2000],
        "title_zh": post.title,
        "store_name": result.get("store_name"),
        "discount_text": result.get("discount_text"),
        "expires_at": result.get("expires_at"),
        **trans,
    }
    row = upsert_coupon(record)
    if row:
        print(f"\n{'='*50}")
        print(f"  [SAVED] id={row.get('id','?')[:8]}")
        print(f"  中文標題: {record['title_zh']}")
        print(f"  印尼語: {trans.get('title_id')}")
        print(f"  越南語: {trans.get('title_vi')}")
        print(f"  泰語: {trans.get('title_th')}")
        print(f"  折扣: {record.get('discount_text')}")
        print(f"  分類: {record.get('category')}")
        print(f"  到期: {record.get('expires_at')}")
        print(f"{'='*50}")
        saved += 1
        break  # 找到一筆就停

if saved == 0:
    print("\n[RESULT] PTT 這批沒找到有效優惠券，換 Dcard 試試。")
