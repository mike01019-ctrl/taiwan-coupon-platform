import time
import httpx
from typing import List
from .base import BaseScraper, Post

API_BASE = "https://www.dcard.tw/service/api/v2"
FORUMS = ["lifeismoney", "shopping"]
POST_LIMIT = 30


def _get(client: httpx.Client, url: str, params: dict = None, retries: int = 3):
    for attempt in range(retries):
        try:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)


class DcardScraper(BaseScraper):
    name = "dcard"

    def fetch(self) -> List[Post]:
        posts = []
        with httpx.Client(timeout=20, headers={"User-Agent": "Mozilla/5.0"}) as client:
            for forum in FORUMS:
                try:
                    posts.extend(self._fetch_forum(client, forum))
                except Exception as e:
                    print(f"  [DCARD] Forum {forum} error: {e}")
        return posts

    def _fetch_forum(self, client: httpx.Client, forum: str) -> List[Post]:
        items = _get(client, f"{API_BASE}/posts", {"forumAlias": forum, "limit": POST_LIMIT})

        posts = []
        for item in items:
            post_id = item.get("id")
            title = item.get("title", "").strip()
            excerpt = item.get("excerpt", "")
            source_url = f"https://www.dcard.tw/f/{forum}/p/{post_id}"

            try:
                detail = _get(client, f"{API_BASE}/posts/{post_id}")
                content = detail.get("content", excerpt)[:3000]
                time.sleep(1)
            except Exception:
                content = excerpt[:3000]

            posts.append(Post(
                source="dcard",
                source_url=source_url,
                title=title,
                content=content,
            ))

        return posts
