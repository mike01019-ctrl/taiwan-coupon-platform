#!/usr/bin/env python3
"""測試全聯和7-ELEVEN爬蟲，每個最多存3筆"""
import os, sys
from dotenv import load_dotenv
load_dotenv()

required = ["SUPABASE_URL", "SUPABASE_SERVICE_KEY", "GROQ_API_KEY"]
missing = [k for k in required if not os.environ.get(k)]
if missing:
    print(f"[ERROR] Missing: {', '.join(missing)}")
    sys.exit(1)

from scrapers.pxmart import PXMartScraper
from scrapers.seven_eleven import SevenElevenScraper
from agents.filter_agent import filter_coupon
from agents.translation_agent import translate_coupon
from db.supabase_client import upsert_coupon, is_duplicate

def run_scraper(scraper, max_save=3):
    name = scraper.name.upper()
    print(f"\n{'='*60}")
    print(f"[{name}] Starting...")
    posts = scraper.fetch()
    print(f"[{name}] {len(posts)} posts fetched")

    saved = 0
    for post in posts:
        if saved >= max_save:
            print(f"[{name}] Reached max_save={max_save}, stopping")
            break

        if is_duplicate(post.source_url):
            print(f"  [SKIP] dup: {post.title[:40]}")
            continue

        print(f"  [FILTER] {post.title[:55]}")
        result = filter_coupon(post.title, post.content)
        if not result.get("is_valid"):
            print(f"  [INVALID] skip")
            continue

        print(f"  [VALID] category={result.get('category')} store={result.get('store_name')}")
        trans = translate_coupon(post.title, post.content)
        if not trans:
            print("  [WARN] translation failed, skip")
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
            def safe(s): return (s or "").encode("ascii","replace").decode()
            print(f"\n  [SAVED] id={row.get('id','?')[:8]}")
            print(f"     ZH: {safe(record['title_zh'])[:50]}")
            print(f"     ID: {safe(trans.get('title_id',''))[:50]}")
            print(f"     VI: {safe(trans.get('title_vi',''))[:50]}")
            print(f"     TH: {safe(trans.get('title_th',''))[:50]}")
            print(f"     Discount: {safe(record.get('discount_text',''))[:40]}")
            print(f"     Expires: {record.get('expires_at')}")
            saved += 1

    print(f"[{name}] Done. Saved {saved} coupons.\n")
    return saved

total = 0
total += run_scraper(PXMartScraper(), max_save=3)
total += run_scraper(SevenElevenScraper(), max_save=3)
print(f"\n{'='*60}")
print(f"Total saved: {total}")
