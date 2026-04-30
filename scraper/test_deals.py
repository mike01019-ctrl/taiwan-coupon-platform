#!/usr/bin/env python3
"""測試 PTT + Dcard 商品折扣爬取，最多存5筆"""
import os, sys, io
from dotenv import load_dotenv
load_dotenv()

required = ["SUPABASE_URL", "SUPABASE_SERVICE_KEY", "GROQ_API_KEY"]
missing = [k for k in required if not os.environ.get(k)]
if missing:
    print(f"[ERROR] Missing: {', '.join(missing)}")
    sys.exit(1)

from scrapers.ptt import PTTScraper
from scrapers.dcard import DcardScraper
from agents.filter_agent import filter_coupon
from agents.translation_agent import translate_coupon
from db.supabase_client import upsert_coupon, is_duplicate

def safe(s): return (s or "").encode("ascii", "replace").decode()

def run(scraper, max_save=5):
    name = scraper.name.upper()
    print(f"\n{'='*60}")
    print(f"[{name}] Fetching...")
    posts = scraper.fetch()
    print(f"[{name}] {len(posts)} candidate posts fetched")

    saved = 0
    for post in posts:
        if saved >= max_save:
            break
        if is_duplicate(post.source_url):
            continue
        print(f"\n  [FILTER] {safe(post.title)[:60]}")
        result = filter_coupon(post.title, post.content)
        if not result.get("is_valid"):
            print(f"    -> INVALID")
            continue

        print(f"    -> VALID | {safe(result.get('category'))} | {safe(result.get('store_name'))}")
        print(f"    -> discount: {safe(result.get('discount_text'))}")
        trans = translate_coupon(post.title, post.content)
        if not trans:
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
            print(f"\n  [SAVED] id={row.get('id','?')[:8]}")
            print(f"    ZH: {safe(record['title_zh'])[:60]}")
            print(f"    ID: {safe(trans.get('title_id',''))[:60]}")
            print(f"    VI: {safe(trans.get('title_vi',''))[:60]}")
            saved += 1

    print(f"\n[{name}] Saved {saved} coupons.")
    return saved

total = 0
total += run(PTTScraper(), max_save=5)
total += run(DcardScraper(), max_save=5)
print(f"\n{'='*60}")
print(f"Total saved: {total}")
