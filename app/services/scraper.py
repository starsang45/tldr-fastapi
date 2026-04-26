import asyncio
from playwright.async_api import async_playwright

# Windows Python 3.14 호환성 fix
asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


async def scrape_url(url: str) -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            text = await page.evaluate("() => document.body.innerText.slice(0, 4000)")
            return text.strip()
        finally:
            await browser.close()