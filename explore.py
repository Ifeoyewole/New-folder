import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://toyan-memory-game.vercel.app/")
        await asyncio.sleep(3) # Wait for page to render
        body = await page.evaluate("document.body.innerHTML")
        with open("explore_body.html", "w", encoding="utf-8") as f:
            f.write(body)
        await browser.close()

asyncio.run(main())
