import time
import requests
from bs4 import BeautifulSoup
from typing import List
from .base import BaseScraper, Post

BASE_URL = "https://www.ptt.cc"
BOARDS = ["CVS", "Lifeismoney"]

_session = requests.Session()
_session.cookies.set("over18", "1")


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


class PTTScraper(BaseScraper):
    name = "ptt"

    def fetch(self) -> List[Post]:
        posts = []
        for board in BOARDS:
            try:
                posts.extend(self._fetch_board(board))
            except Exception as e:
                print(f"  [PTT] Board {board} error: {e}")
        return posts

    def _fetch_board(self, board: str) -> List[Post]:
        resp = _get(f"{BASE_URL}/bbs/{board}/index.html")
        soup = BeautifulSoup(resp.text, "lxml")

        posts = []
        for item in soup.select(".r-ent"):
            title_el = item.select_one(".title a")
            if not title_el:
                continue
            title = title_el.text.strip()
            href = BASE_URL + title_el["href"]

            try:
                post = self._fetch_post(title, href)
                if post:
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
