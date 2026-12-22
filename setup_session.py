import asyncio
import os
import sys
from playwright.async_api import async_playwright

async def setup_session():
    # Use a completely fresh folder name to avoid any 'locked' file issues
    profile_dir = os.path.join(os.getcwd(), 'auth', 'webtop_session')
    
    async with async_playwright() as p:
        if not os.path.exists(profile_dir):
            os.makedirs(profile_dir)
            
        print(f"Launching BUNDLED CHROMIUM with profile: {profile_dir}")
        print("\n*** ACTION REQUIRED ***")
        print("1. In the browser that opens, sign in to your Google Account.")
        print("2. Sign in to Webtop (Mashov).")
        print("3. Once you are done and see the dashboard, simply CLOSE THE BROWSER WINDOW.")
        
        # Use standard chromium persistent context (This just worked in the test!)
        context = await p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=False,
            viewport={'width': 1280, 'height': 800}
        )
        
        page = await context.new_page()
        await page.goto("https://webtop.smartschool.co.il")
        
        # Wait for user to close the browser
        print("\nWaiting for you to finish and close the window...")
        while True:
            try:
                if len(context.pages) == 0:
                    break
                await asyncio.sleep(1)
            except:
                break
                
        print("\n✅ Session setup complete. Closing...")
        await context.close()

if __name__ == "__main__":
    asyncio.run(setup_session())
