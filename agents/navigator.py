import os
import time
import asyncio
import hashlib
import random
from datetime import datetime
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
from dotenv import load_dotenv

load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

class Navigator:
    def __init__(self, debug=False):
        self.debug = debug
        self.screenshots_dir = 'screenshots'
        if not os.path.exists(self.screenshots_dir):
            os.makedirs(self.screenshots_dir)
        self.playwright = None
        self.browser = None
        self.context = None

    async def start(self):
        """Connect to the running Chrome instance"""
        if self.context: return
        self.playwright = await async_playwright().start()
        print("🔗 Connecting to running Chrome on port 9223...")
        try:
            self.browser = await self.playwright.chromium.connect_over_cdp("http://127.0.0.1:9223")
            self.context = self.browser.contexts[0]
            print("✅ Connected to your real Chrome!")
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            print('👉 Make sure you ran: & "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port=9223')
            raise e

    async def run_smart_sync(self):
        """The full intelligent pipeline requested by the user"""
        if not self.context: await self.start()
        page = self.context.pages[0] if self.context.pages else await self.context.new_page()
        await Stealth().apply_stealth_async(page)
        
        # 1. Home and Login
        print("🏠 Navigating to Webtop Home...")
        await page.goto("https://webtop.smartschool.co.il/", wait_until="networkidle")
        await asyncio.sleep(3)
        
        if await page.locator('input[formcontrolname="username"]').count() > 0:
            print("🔑 Login page detected. Logging in...")
            await page.fill('input[formcontrolname="username"]', os.getenv("WEBTOP_USER"))
            await page.fill('input[formcontrolname="password"]', os.getenv("WEBTOP_PASS"))
            await page.click('button[type="submit"]')
            await page.wait_for_load_state("networkidle")
            await asyncio.sleep(5)
        
        # 2. Student Card
        await page.goto("https://webtop.smartschool.co.il/Student_Card/11", wait_until="networkidle")
        await asyncio.sleep(5)
        
        # 3. Dropdown Loop
        results = []
        try:
            dropdown = page.locator("mat-select, .mat-select-trigger, .mat-select-arrow-wrapper").first
            if await dropdown.count() > 0:
                await dropdown.click()
                await asyncio.sleep(1.5)
                options = page.locator("mat-option")
                count = await options.count()
                print(f"👨‍🎓 Found {count} students.")
                
                for i in range(count):
                    if i > 0:
                        await dropdown.click()
                        await asyncio.sleep(1.5)
                        options = page.locator("mat-option")
                    
                    option = options.nth(i)
                    name = (await option.inner_text()).strip()
                    print(f"👉 Selecting {i+1}/{count}: {name}")
                    await option.click()
                    await asyncio.sleep(5)
                    results.append(await self._process_current_student(page, name))
            else:
                results.append(await self._process_current_student(page, "Default"))
        except Exception as e:
            print(f"⚠️ Error: {e}")
        return results

    async def _process_current_student(self, page, name):
        today = datetime.now().strftime('%d/%m/%Y')
        print(f"🔍 Searching for {today} for {name}...")
        for _ in range(15):
            date_el = page.get_by_text(today).first
            if await date_el.count() > 0 and await date_el.is_visible():
                print(f"📅 Found {today}!")
                await date_el.scroll_into_view_if_needed()
                container = date_el.locator("xpath=./ancestor::mat-card | ./ancestor::tr | ./ancestor::div[contains(@class, 'card')]").first
                path = os.path.join(self.screenshots_dir, f"homework_{name.replace(' ', '_')}.png")
                await container.screenshot(path=path)
                with open(path, "rb") as f: h = hashlib.md5(f.read()).hexdigest()
                return {'student_name': name, 'screenshot_path': path, 'screenshot_hash': h, 'status': 'success'}
            await page.mouse.wheel(0, 700)
            await asyncio.sleep(1.5)
        return {'student_name': name, 'status': 'not_found'}

    async def stop(self):
        if self.browser: await self.browser.close()
        if self.playwright: await self.playwright.stop()
        self.context = None
