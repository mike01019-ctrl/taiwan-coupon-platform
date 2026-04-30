import time
import requests
from bs4 import BeautifulSoup
from typing import List
from .base import BaseScraper, Post

BASE = "https://www.pxmart.com.tw"
LIST_URL = f"{BASE}/campaign/latest"

_SESSION = None

def _session():
    global _SESSION
    if _SESSION is None:
        _SESSION = requests.Session()
        _SESSION.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-TW,zh;q=0.9",
            "Referer": BASE,
        })
    return _SESSION


def _fetch(url: str, retries: int = 3) -> requests.Response | None:
    for i in range(retries):
        try:
            r = _session().get(url, timeout=15)
            if r.status_code == 200:
                return r
        except Exception as e:
            print(f"  [PXMART] fetch error ({i+1}/{retries}): {e}")
            time.sleep(1)
    return None


def _parse(r: requests.Response) -> BeautifulSoup:
    text = r.content.decode("utf-8", errors="replace")
    return BeautifulSoup(text, "html.parser")


class PXMartScraper(BaseScraper):
    name = "pxmart"

    def fetch(self) -> List[Post]:
        print("  [PXMART] Fetching campaign list...")
        r = _fetch(LIST_URL)
        if not r:
            print("  [PXMART] Cannot reach campaign/latest")
            return []

        soup = _parse(r)
        # Extract campaign links: /campaign/latest/<name>
        seen = set()
        campaign_links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "/campaign/latest/" not in href:
                continue
            full_url = BASE + href if href.startswith("/") else href
            if full_url in seen:
                continue
            seen.add(full_url)
            text = a.get_text(strip=True)
            # Skip expired ones
            if "活動已結束" in text:
                continue
            campaign_links.append((full_url, text))

        print(f"  [PXMART] Found {len(campaign_links)} active campaigns")

        posts = []
        for url, link_text in campaign_links[:15]:  # limit to 15
            time.sleep(0.5)
            r2 = _fetch(url)
            if not r2:
                continue
            soup2 = _parse(r2)

            # Title: page title or link text
            title = ""
            if soup2.title and soup2.title.string:
                raw = soup2.title.string.strip()
                # strip site name suffix
                title = raw.split("|")[0].strip() if "|" in raw else raw

            if not title:
                title = link_text[:80]

            # Content: main article/section text
            # Try to get the main content area
            content_el = (
                soup2.find("article")
                or soup2.find("main")
                or soup2.find("section", class_=lambda c: c and "campaign" in c.lower())
                or soup2.find("div", class_=lambda c: c and "content" in c.lower())
            )
            if content_el:
                content = content_el.get_text(" ", strip=True)
            else:
                # Fallback: strip nav/footer and get body text
                for tag in soup2.find_all(["nav", "footer", "header", "script", "style"]):
                    tag.decompose()
                content = soup2.get_text(" ", strip=True)

            content = content[:3000]
            if not content or len(content) < 10:
                content = title

            posts.append(Post(
                source="pxmart",
                source_url=url,
                title=title,
                content=content,
            ))
            print(f"  [PXMART] Scraped: {title[:50]}")

        return posts
