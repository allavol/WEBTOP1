import asyncio
import pickle
import os
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Load configuration
load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

async def login():
    async with async_playwright() as p:
        # Launch headless browser for automation
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        # Navigate to Webtop
        base_url = os.getenv('WEBTOP_BASE_URL', 'https://webtop.smartschool.co.il')
        print(f"Navigating to {base_url}...")
        await page.goto(base_url)

        # Fill credentials
        user = os.getenv('WEBTOP_USER')
        password = os.getenv('WEBTOP_PASS')
        
        if user and password:
            print("Filling credentials...")
            await page.fill('input[name="username"]', user)
            await page.fill('input[name="password"]', password)
            
            # Click cookies button if it exists
            try:
                cookies_btn = page.locator('button:has-text("אשר cookies")')
                if await cookies_btn.is_visible():
                    await cookies_btn.click()
            except:
                pass

            print("Clicking login...")
            await page.click('button:has-text("כניסה")')
            
            # Wait for navigation or CAPTCHA
            await asyncio.sleep(5) 
            
            # Check if we are on dashboard
            if "dashboard" in page.url or "Home" in page.url:
                print("Login successful!")
            else:
                print(f"Current URL: {page.url}")
                print("Checking for reCAPTCHA...")
                if await page.locator('iframe[title="reCAPTCHA"]').is_visible():
                    print("reCAPTCHA detected. Automated login might fail.")
            
            # Take screenshot
            screenshot_path = 'screenshots/login_result.png'
            if not os.path.exists('screenshots'):
                os.makedirs('screenshots')
            await page.screenshot(path=screenshot_path)
            print(f"Screenshot saved to {screenshot_path}")

        # Save cookies anyway if needed
        cookies = await context.cookies()
        if not os.path.exists('auth'):
            os.makedirs('auth')
        with open('auth/session.pkl', 'wb') as f:
            pickle.dump(cookies, f)
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(login())
