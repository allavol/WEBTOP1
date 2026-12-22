import asyncio
import os
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def capture_full():
    profile_dir = os.path.join(os.getcwd(), 'auth', 'automation_profile')
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)
        
        url = "https://webtop.smartschool.co.il/Student_Card/11"
        print(f"Navigating to {url}...")
        await page.goto(url, wait_until="networkidle")
        await asyncio.sleep(5)
        
        path = "screenshots/full_page_debug.png"
        await page.screenshot(path=path, full_page=True)
        print(f"Full page screenshot saved to {path}")
        await context.close()

if __name__ == "__main__":
    asyncio.run(capture_full())
