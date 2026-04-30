import asyncio
from typing import List
from playwright.async_api import async_playwright, Page
from .base import BaseScraper, Post

BASE = "https://www.carrefour.com.tw"
EVENT_URL = f"{BASE}/event"


async def _scrape(page: Page) -> List[Post]:
    await page.goto(EVENT_URL, timeout=30000)
    await page.wait_for_load_state("networkidle", timeout=20000)

    items = await page.query_selector_all("article, .campaign-item, .promo-item, .event-item")
    posts = []

    for item in items[:25]:
        try:
            title_el = await item.query_selector("h2, h3, h4, .title, .campaign-title")
            title = (await title_el.inner_text()).strip() if title_el else ""
            if not title:
                continue

            link_el = await item.query_selector("a[href]")
            href = await link_el.get_attribute("href") if link_el else None
            if href and href.startswith("/"):
                href = BASE + href
            if not href:
                href = EVENT_URL

            desc_el = await item.query_selector("p, .desc, .content, .summary")
            content = (await desc_el.inner_text()).strip() if desc_el else title

            posts.append(Post(source="carrefour", source_url=href, title=title, content=content[:3000]))
        except Exception as e:
            print(f"  [CARREFOUR] Item parse error: {e}")

    return posts


class CarrefourScraper(BaseScraper):
    name = "carrefour"

    def fetch(self) -> List[Post]:
        return asyncio.run(self._run())

    async def _run(self) -> List[Post]:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            try:
                return await _scrape(page)
            except Exception as e:
                print(f"  [CARREFOUR] Page error: {e}")
                return []
            finally:
                await browser.close()
