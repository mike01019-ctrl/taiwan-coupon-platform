import os
from functools import lru_cache
from supabase import create_client, Client


@lru_cache(maxsize=1)
def _client() -> Client:
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_SERVICE_KEY"]
    return create_client(url, key)


def is_duplicate(source_url: str) -> bool:
    """回傳 True 表示此 source_url 已存在於資料庫。"""
    try:
        result = _client().table("coupons").select("id").eq("source_url", source_url).execute()
        return len(result.data) > 0
    except Exception as e:
        print(f"  [DB] is_duplicate error: {e}")
        return False


def upsert_coupon(record: dict) -> dict | None:
    """新增或更新優惠券，回傳儲存後的資料列；失敗回傳 None。"""
    try:
        result = (
            _client()
            .table("coupons")
            .upsert(record, on_conflict="source_url")
            .execute()
        )
        return result.data[0] if result.data else None
    except Exception as e:
        print(f"  [DB] upsert_coupon error: {e}")
        return None


def deactivate_expired() -> None:
    """呼叫 Supabase 預存程序將 expires_at < now() 的優惠設為 is_active=false。"""
    try:
        _client().rpc("deactivate_expired_coupons").execute()
        print("  [DB] Expired coupons deactivated.")
    except Exception as e:
        print(f"  [DB] deactivate_expired error: {e}")
