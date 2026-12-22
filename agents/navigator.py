"""Navigator: plain Playwright with a persistent profile.

No stealth plugins, no input simulation. The login is done once by hand
with setup_session.py and the saved profile is reused.
If the site asks for a login or shows a challenge, we stop and report.
"""
import os
from playwright.async_api import async_playwright
from dotenv import load_dotenv

load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

PROFILE_DIR = os.path.join(os.getcwd(), "auth", "webtop_session")
BASE_URL = os.getenv("WEBTOP_BASE_URL", "https://webtop.smartschool.co.il")
START_URL = os.getenv("WEBTOP_START_URL", BASE_URL + "/Student_Card/11")
SCREENSHOTS_DIR = "screenshots"

BLOCK_MARKERS = ("captcha", "access denied", "403 forbidden", "unusual traffic")


class SessionExpired(Exception):
    pass


class Blocked(Exception):
    pass


class Navigator:
    def __init__(self):
        self.playwright = None
        self.context = None
        os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

    async def start(self):
        if not os.path.isdir(PROFILE_DIR):
            raise SessionExpired("No saved profile. Run setup_session.py first.")
        self.playwright = await async_playwright().start()
        self.context = await self.playwright.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            viewport={"width": 1280, "height": 900},
        )

    async def stop(self):
        if self.context:
            await self.context.close()
        if self.playwright:
            await self.playwright.stop()
        self.context = None
        self.playwright = None

    async def _check_state(self, page):
        if await page.locator('input[formcontrolname="username"]').count() > 0:
            raise SessionExpired("Login form is showing.")
        if "login" in page.url.lower():
            raise SessionExpired(f"Redirected to {page.url}")
        if await page.locator('iframe[src*="captcha"]').count() > 0:
            raise Blocked("Challenge frame on the page.")
        body = (await page.inner_text("body")).lower()
        for marker in BLOCK_MARKERS:
            if marker in body:
                raise Blocked(f"Page contains '{marker}'.")

    async def open_student_card(self):
        page = self.context.pages[0] if self.context.pages else await self.context.new_page()
        await page.goto(START_URL, wait_until="domcontentloaded")
        try:
            await page.wait_for_load_state("networkidle", timeout=20000)
        except Exception:
            pass
        await page.wait_for_timeout(3000)
        await self._check_state(page)
        return page

    async def list_students(self, page):
        """Return the names in the student dropdown, or [None] if there is no dropdown."""
        dropdown = page.locator("mat-select").first
        if await dropdown.count() == 0:
            return [None]
        await dropdown.click()
        await page.wait_for_timeout(1500)
        options = page.locator("mat-option")
        names = []
        for i in range(await options.count()):
            names.append((await options.nth(i).inner_text()).strip())
        await page.keyboard.press("Escape")
        await page.wait_for_timeout(800)
        return names

    async def select_student(self, page, index):
        dropdown = page.locator("mat-select").first
        await dropdown.click()
        await page.wait_for_timeout(1500)
        await page.locator("mat-option").nth(index).click()
        try:
            await page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
        await page.wait_for_timeout(3000)
        await self._check_state(page)

    async def find_day_container(self, page, date_str):
        """Scroll until the date shows, return the surrounding container locator or None."""
        for _ in range(15):
            date_el = page.get_by_text(date_str).first
            if await date_el.count() > 0 and await date_el.is_visible():
                await date_el.scroll_into_view_if_needed()
                return date_el.locator(
                    "xpath=./ancestor::mat-card | ./ancestor::tr | ./ancestor::div[contains(@class,'card')]"
                ).first
            await page.mouse.wheel(0, 700)
            await page.wait_for_timeout(1200)
        return None

    async def extract_today(self, page, date_str, label="student"):
        container = await self.find_day_container(page, date_str)
        if container is None or await container.count() == 0:
            return None
        text = (await container.inner_text()).strip()
        safe = "".join(c if c.isalnum() else "_" for c in (label or "student"))
        path = os.path.join(SCREENSHOTS_DIR, f"homework_{safe}.png")
        await container.screenshot(path=path)
        return {"text": text, "screenshot_path": path}
