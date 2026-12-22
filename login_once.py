import asyncio
import pickle
import os
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Load configuration
load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

async def login():
    async with async_playwright() as p:
        # Launch visible browser
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        # Navigate to Webtop
        base_url = os.getenv('WEBTOP_BASE_URL', 'https://webtop.smartschool.co.il')
        print(f"Navigating to {base_url}...")
        await page.goto(base_url)

        # Fill credentials if selectors are known, otherwise user can do it manually
        user = os.getenv('WEBTOP_USER')
        password = os.getenv('WEBTOP_PASS')
        
        if user and password:
            print("Attempting to fill credentials...")
            try:
                # Common selectors for Webtop (might need adjustment)
                await page.fill('input[name="username"]', user)
                await page.fill('input[name="password"]', password)
                # We don't click login automatically to allow user to check/solve CAPTCHA
            except Exception as e:
                print(f"Could not auto-fill: {e}. Please fill manually.")

        print("\n*** MANUAL ACTION REQUIRED ***")
        print("1. Log in manually (if not auto-filled).")
        print("2. Solve any CAPTCHA or handle MFA.")
        print("3. Once you are fully logged in and see the dashboard, come back here.")
        
        input("\nPress Enter here once you have logged in and are on the dashboard...")

        # Save cookies
        cookies = await context.cookies()
        auth_dir = 'auth'
        if not os.path.exists(auth_dir):
            os.makedirs(auth_dir)
            
        with open('auth/session.pkl', 'wb') as f:
            pickle.dump(cookies, f)
            
        print("\nSession saved successfully to auth/session.pkl")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(login())
