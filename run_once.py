"""One run: check every student, send new or changed homework to Telegram.

Scheduled hourly 14:00-20:00 by install_task.bat.
Use --force to ignore the time window.
"""
import asyncio
import hashlib
import json
import os
import sys
import time
import traceback
from datetime import datetime

from agents.navigator import Navigator, SessionExpired, Blocked
from agents.notifier import Notifier

STATE_DIR = "state"
STATE_PATH = os.path.join(STATE_DIR, "seen.json")
LOCK_PATH = os.path.join(STATE_DIR, "run.lock")
SEND_SCREENSHOT = os.getenv("SEND_SCREENSHOT", "false").lower() == "true"
EMPTY_MARKER = "טרם הוזנו"


def in_window(now):
    if now.hour < 14 or now.hour > 20:
        return False
    return now.hour < 20 or now.minute <= 30


def load_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_state(state):
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def acquire_lock():
    os.makedirs(STATE_DIR, exist_ok=True)
    if os.path.exists(LOCK_PATH) and time.time() - os.path.getmtime(LOCK_PATH) > 1800:
        os.remove(LOCK_PATH)
    try:
        fd = os.open(LOCK_PATH, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
        return True
    except FileExistsError:
        return False


def release_lock():
    if os.path.exists(LOCK_PATH):
        os.remove(LOCK_PATH)


def normalize(text):
    return "\n".join(" ".join(ln.split()) for ln in text.splitlines() if ln.strip())


def alert_once_per_day(notifier, state, kind, message):
    key = f"alert|{kind}|{datetime.now().strftime('%Y-%m-%d')}"
    if key not in state:
        if notifier.send_message(message):
            state[key] = True
            save_state(state)


async def run():
    notifier = Notifier()
    state = load_state()
    today = datetime.now().strftime("%d/%m/%Y")
    nav = Navigator()
    try:
        await nav.start()
        page = await nav.open_student_card()
        names = await nav.list_students(page)
        print(f"Found {len(names)} student(s).")

        for i, name in enumerate(names):
            if name is not None:
                await nav.select_student(page, i)
            label = name or "student"
            res = await nav.extract_today(page, today, label)
            if not res:
                print(f"{label}: no entry for {today}.")
                continue

            text = normalize(res["text"])
            if not text or text.replace(EMPTY_MARKER, "").strip() == "":
                print(f"{label}: nothing entered yet.")
                continue

            digest = hashlib.md5(text.encode("utf-8")).hexdigest()
            key = f"{label}|{today}"
            if state.get(key) == digest:
                print(f"{label}: no change.")
                continue

            header = f"שעורי בית {label}\n{today}\n\n"
            if notifier.send_message(header + text):
                if SEND_SCREENSHOT:
                    notifier.send_image(res["screenshot_path"], caption=label)
                state[key] = digest
                save_state(state)
                print(f"{label}: sent.")
            await asyncio.sleep(3)

    except SessionExpired as e:
        print(f"Session expired: {e}")
        alert_once_per_day(notifier, state, "expired",
                           "WEBTOP: צריך להתחבר מחדש.\nהריצי: python setup_session.py")
    except Blocked as e:
        print(f"Blocked: {e}")
        alert_once_per_day(notifier, state, "blocked",
                           f"WEBTOP: האתר הציג אתגר או חסימה.\n{e}\nהריצה נעצרה.")
    except Exception:
        traceback.print_exc()
        alert_once_per_day(notifier, state, "error", "WEBTOP: שגיאה בריצה. בדקי את logs/run.log")
    finally:
        await nav.stop()


if __name__ == "__main__":
    now = datetime.now()
    if "--force" not in sys.argv and not in_window(now):
        print(f"{now:%H:%M} is outside 14:00-20:30. Exiting.")
        sys.exit(0)
    if not acquire_lock():
        print("Another run is active. Exiting.")
        sys.exit(0)
    try:
        print(f"Run started {now:%Y-%m-%d %H:%M}")
        asyncio.run(run())
    finally:
        release_lock()
