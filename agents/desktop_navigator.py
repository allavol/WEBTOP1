import os
import time
import hashlib
import subprocess
import pyautogui as pg
import pygetwindow as gw
import pyperclip
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

class DesktopNavigator:
    def __init__(self):
        self.username = os.getenv("WEBTOP_USER")
        self.password = os.getenv("WEBTOP_PASS")
        self.screenshots_dir = 'screenshots'
        if not os.path.exists(self.screenshots_dir):
            os.makedirs(self.screenshots_dir)

    async def start(self):
        print("🖥️ Ultimate Simulation Engine Ready.")

    async def _human_type(self, text):
        for char in text:
            pg.write(char)
            time.sleep(0.05)

    def _focus_chrome(self):
        """Force focus on the Chrome window"""
        for _ in range(5):
            windows = gw.getWindowsWithTitle('Google Chrome')
            if windows:
                chrome = windows[0]
                chrome.activate()
                if not chrome.isMaximized:
                    chrome.maximize()
                return True
            time.sleep(1)
        return False

    async def run_smart_simulation(self):
        print("🚀 Starting Ultimate Simulation...")
        
        # 1. Kill and Restart Chrome
        os.system("taskkill /F /IM chrome.exe /T >nul 2>&1")
        time.sleep(2)
        subprocess.Popen(['start', 'chrome', '--profile-directory="Profile 1"'], shell=True)
        time.sleep(5)
        
        if not self._focus_chrome():
            print("❌ Could not find Chrome window.")
            return []

        # 2. Navigate to Home
        print("🏠 Checking Home Page...")
        pg.hotkey('ctrl', 'l')
        await self._human_type("https://webtop.smartschool.co.il/")
        pg.press('enter')
        time.sleep(6)

        # 3. Check for Login using Clipboard
        pg.hotkey('ctrl', 'a')
        pg.hotkey('ctrl', 'c')
        time.sleep(1)
        page_text = pyperclip.paste()
        
        if "שם משתמש" in page_text or "כניסה" in page_text:
            print("🔑 Login detected. Logging in...")
            pg.press('tab', presses=5, interval=0.2)
            pg.hotkey('ctrl', 'a'); pg.press('backspace')
            await self._human_type(self.username)
            pg.press('tab')
            pg.hotkey('ctrl', 'a'); pg.press('backspace')
            await self._human_type(self.password)
            pg.press('enter')
            time.sleep(8)
        else:
            print("✅ Already logged in.")

        # 4. Navigate to Students
        # We will process the students one by one
        # For simplicity in simulation, we'll hit the first student URL
        results = []
        student_urls = ["https://webtop.smartschool.co.il/Student_Card/11"]
        
        for url in student_urls:
            pg.hotkey('ctrl', 'l')
            await self._human_type(url)
            pg.press('enter')
            time.sleep(7)
            
            # Use Ctrl+F to find the date and scroll to it!
            today = datetime.now().strftime('%d/%m/%Y')
            print(f"🔍 Searching for {today} via Ctrl+F...")
            pg.hotkey('ctrl', 'f')
            time.sleep(0.5)
            await self._human_type(today)
            pg.press('enter')
            time.sleep(1)
            pg.press('escape') # Close search bar
            time.sleep(1)
            
            # Capture
            path = os.path.join(self.screenshots_dir, f"homework_sim.png")
            print(f"📸 Capturing {path}...")
            pg.screenshot(path)
            
            with open(path, "rb") as f: h = hashlib.md5(f.read()).hexdigest()
            results.append({
                'student_name': 'לבקוביץ אביב אליזבת',
                'screenshot_path': path,
                'screenshot_hash': h,
                'status': 'success'
            })
            
        return results

    async def stop(self):
        print("🏁 Simulation Finished.")
