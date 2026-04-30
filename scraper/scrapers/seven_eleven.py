import asyncio
import xml.etree.ElementTree as ET
from typing import List
from playwright.async_api import async_playwright
from .base import BaseScraper, Post

BASE = "https://www.7-11.com.tw"
_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"


def _parse_bd_xml(xml_text: str) -> List[Post]:
    """Parse 7-11 BD-type XML (event listing) into Posts."""
    posts = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return posts

    if root.tag not in ("BD", "Ad"):
        return posts

    for item in root.findall("Item"):
        try:
            def txt(tag):
                el = item.find(tag)
                return (el.text or "").strip() if el is not None else ""

            title = txt("APP_BannerTitle") or txt("GA_Title")
            content = txt("Content")
            remark = txt("Remark")
            link = txt("Link") or txt("Url")
            event_id = txt("ID")
            edate = txt("EDate")  # YYYYMMDD

            if not title:
                continue

            # Strip HTML tags from remark
            import re
            remark_plain = re.sub(r"<[^>]+>", " ", remark).strip()
            full_content = " ".join(filter(None, [content, remark_plain]))
            if not full_content:
                full_content = title

            if link and link.startswith("/"):
                link = BASE + link
            if not link:
                if event_id:
                    link = f"{BASE}/special/article_new.aspx?item=Event_{event_id}"
                else:
                    link = BASE + "/"

            posts.append(Post(
                source="7eleven",
                source_url=link,
                title=title,
                content=full_content[:3000],
            ))
        except Exception:
            continue

    return posts


async def _scrape() -> List[Post]:
    captured: list[str] = []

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

        async def on_response(resp):
            if "readxml.aspx" in resp.url:
                try:
                    body = await resp.text()
                    if body.strip().startswith("<?xml") or body.strip().startswith("<BD") or body.strip().startswith("<Ad"):
                        captured.append(body)
                except Exception:
                    pass

        page.on("response", on_response)

        await page.goto(BASE + "/", timeout=30000, wait_until="domcontentloaded")
        await page.wait_for_timeout(8000)

        await browser.close()

    print(f"  [7-ELEVEN] Captured {len(captured)} XML responses")

    posts = []
    seen_urls = set()
    for xml_text in captured:
        for post in _parse_bd_xml(xml_text):
            if post.source_url not in seen_urls:
                seen_urls.add(post.source_url)
                posts.append(post)

    return posts


class SevenElevenScraper(BaseScraper):
    name = "7eleven"

    def fetch(self) -> List[Post]:
        return asyncio.run(_scrape())
