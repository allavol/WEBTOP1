import asyncio
import sys
from playwright.async_api import async_playwright

async def test_launch():
    async with async_playwright() as p:
        print("Attempting to launch standard Chromium...")
        try:
            # Try headless first as it's more likely to work if there's a display issue
            browser = await p.chromium.launch(headless=True)
            print("SUCCESS: Headless browser launched.")
            await browser.close()
            
            # Now try headed
            print("Attempting to launch HEADED Chromium...")
            browser = await p.chromium.launch(headless=False)
            print("SUCCESS: Headed browser launched.")
            await browser.close()
            
        except Exception as e:
            print(f"FAILURE: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    # Ensure stdout handles encoding properly
    if sys.stdout.encoding != 'utf-8':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    asyncio.run(test_launch())
