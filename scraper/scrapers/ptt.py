import time
import requests
from bs4 import BeautifulSoup
from typing import List
from .base import BaseScraper, Post

BASE_URL = "https://www.ptt.cc"

# Lifeismoney: [情報] deals. CVS: [商品] with promo, [情報] deals.
BOARDS = [
    ("Lifeismoney", ["[情報]", "[限時]", "[折扣]"]),
    ("CVS", ["[情報]", "[商品]"]),
]

_session = requests.Session()
_session.cookies.set("over18", "1")
_session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "text/html,*/*;q=0.8",
})

# Keywords that indicate actual product discounts (not pure reviews)
DISCOUNT_KEYWORDS = [
    "特價", "折", "買一送一", "買1送1", "買N送M", "優惠", "半價", "打折",
    "元", "降價", "本週", "限時", "活動", "券後", "折扣", "免費", "贈",
    "送一", "送M", "便宜", "划算", "cp值", "破盤", "骨折", "周年慶",
]


def _get(url: str, retries: int = 3) -> requests.Response:
    for attempt in range(retries):
        try:
            resp = _session.get(url, timeout=15)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return resp
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)


def _has_discount(title: str, content: str) -> bool:
    """Quick check if post likely contains a discount (pre-filter before AI)."""
    combined = title + " " + content
    return any(kw in combined for kw in DISCOUNT_KEYWORDS)


class PTTScraper(BaseScraper):
    name = "ptt"

    def fetch(self) -> List[Post]:
        posts = []
        for board, allowed_prefixes in BOARDS:
            try:
                posts.extend(self._fetch_board(board, allowed_prefixes))
            except Exception as e:
                print(f"  [PTT] Board {board} error: {e}")
        return posts

    def _fetch_board(self, board: str, allowed_prefixes: list) -> List[Post]:
        # Scrape 2 pages (latest + one previous)
        all_posts = []
        resp = _get(f"{BASE_URL}/bbs/{board}/index.html")
        soup = BeautifulSoup(resp.text, "lxml")

        # Find prev page link
        prev_link = soup.select_one(".btn-group-paging a:nth-child(2)")
        pages = [f"{BASE_URL}/bbs/{board}/index.html"]
        if prev_link and prev_link.get("href"):
            pages.append(BASE_URL + prev_link["href"])

        for page_url in pages:
            try:
                r = _get(page_url)
                s = BeautifulSoup(r.text, "lxml")
                all_posts.extend(self._parse_list(s, board, allowed_prefixes))
            except Exception as e:
                print(f"  [PTT] Page error {page_url}: {e}")

        return all_posts

    def _parse_list(self, soup: BeautifulSoup, board: str, allowed_prefixes: list) -> List[Post]:
        posts = []
        for item in soup.select(".r-ent"):
            title_el = item.select_one(".title a")
            if not title_el:
                continue
            title = title_el.text.strip()

            # Only scrape posts with allowed prefixes
            if allowed_prefixes and not any(title.startswith(p) for p in allowed_prefixes):
                continue

            href = BASE_URL + title_el["href"]
            try:
                post = self._fetch_post(title, href)
                if post and _has_discount(post.title, post.content):
                    posts.append(post)
                time.sleep(0.5)
            except Exception as e:
                print(f"  [PTT] Post error {href}: {e}")

        return posts

    def _fetch_post(self, title: str, url: str) -> Post | None:
        resp = _get(url)
        soup = BeautifulSoup(resp.text, "lxml")

        content_el = soup.select_one("#main-content")
        if not content_el:
            return None

        for meta in content_el.select(".article-metaline, .article-metaline-right, .push"):
            meta.decompose()

        content = content_el.get_text("\n", strip=True)[:3000]
        return Post(source="ptt", source_url=url, title=title, content=content)
