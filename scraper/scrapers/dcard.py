import asyncio
import re
import json
from typing import List
from playwright.async_api import async_playwright
from .base import BaseScraper, Post

BASE = "https://www.dcard.tw"
FORUMS = [
    ("lifeismoney", "省錢"),
    ("shopping", "購物"),
]

_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

DISCOUNT_KEYWORDS = [
    "特價", "折", "買一送一", "買1送1", "優惠", "半價", "打折", "元",
    "降價", "本週", "限時", "券後", "免費", "贈", "便宜", "划算", "破盤",
]


def _has_discount(title: str, content: str = "") -> bool:
    combined = title + " " + content
    return any(kw in combined for kw in DISCOUNT_KEYWORDS)


async def _scrape_forum(page, forum: str) -> List[Post]:
    """Scrape a Dcard forum by loading the page and reading rendered HTML."""
    posts = []
    url = f"{BASE}/f/{forum}"
    try:
        await page.goto(url, timeout=30000, wait_until="domcontentloaded")
        await page.wait_for_timeout(4000)

        # Extract post links and titles from rendered DOM
        # Dcard renders articles as <article> or <div> with data attributes
        # Try to get post cards
        items = await page.query_selector_all("article, [class*='Post_container'], [class*='post'], [data-key]")

        if not items:
            # Fallback: get all links that look like post URLs
            links = await page.query_selector_all("a[href*='/f/']")
            for el in links[:50]:
                href = await el.get_attribute("href") or ""
                text = (await el.inner_text()).strip().replace("\n", " ")[:60]
                if "/p/" in href and text and _has_discount(text):
                    full_url = BASE + href if href.startswith("/") else href
                    posts.append(Post(source="dcard", source_url=full_url, title=text, content=text))
            return posts

        for item in items[:30]:
            try:
                # Get link
                link_el = await item.query_selector("a[href*='/p/']")
                if not link_el:
                    continue
                href = await link_el.get_attribute("href") or ""
                full_url = BASE + href if href.startswith("/") else href

                # Get title
                title_el = await item.query_selector("h2, h3, [class*='title'], [class*='Title']")
                title = (await title_el.inner_text()).strip() if title_el else ""
                if not title:
                    title = (await item.inner_text()).strip().split("\n")[0][:80]

                if not title or not _has_discount(title):
                    continue

                # Get excerpt
                excerpt_el = await item.query_selector("p, [class*='excerpt'], [class*='Excerpt']")
                excerpt = (await excerpt_el.inner_text()).strip() if excerpt_el else ""

                posts.append(Post(
                    source="dcard",
                    source_url=full_url,
                    title=title,
                    content=(excerpt or title)[:3000],
                ))
            except Exception:
                continue

        print(f"  [DCARD] {forum}: {len(posts)} discount posts from rendered page")

    except Exception as e:
        print(f"  [DCARD] {forum} error: {e}")

    return posts


async def _fetch_post_content(page, post: Post) -> Post:
    """Fetch full post content by visiting the post page."""
    try:
        await page.goto(post.source_url, timeout=20000, wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)

        content_el = await page.query_selector("[class*='content'], [class*='Content'], article p")
        if content_el:
            content = (await content_el.inner_text()).strip()[:3000]
            if content:
                return Post(
                    source=post.source,
                    source_url=post.source_url,
                    title=post.title,
                    content=content,
                )
    except Exception:
        pass
    return post


async def _scrape() -> List[Post]:
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        ctx = await browser.new_context(
            user_agent=_UA,
            locale="zh-TW",
            viewport={"width": 1280, "height": 900},
        )
        page = await ctx.new_page()
        await page.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )

        all_posts = []
        for forum, label in FORUMS:
            print(f"  [DCARD] Scraping {label}版...")
            forum_posts = await _scrape_forum(page, forum)
            all_posts.extend(forum_posts)

        await browser.close()

    return all_posts


class DcardScraper(BaseScraper):
    name = "dcard"

    def fetch(self) -> List[Post]:
        return asyncio.run(_scrape())
