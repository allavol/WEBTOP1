"""Diagnostic. Saves what the student card page looks like so selectors can be fixed.

Run:  python inspect_page.py
Output goes to dump/. It contains your child's data.
Remove names before sharing anything from it.
"""
import asyncio
import os
from datetime import datetime
from agents.navigator import Navigator

OUT = "dump"


async def main():
    os.makedirs(OUT, exist_ok=True)
    nav = Navigator()
    await nav.start()
    try:
        page = await nav.open_student_card()
        names = await nav.list_students(page)
        print(f"Dropdown entries: {len(names)}")

        with open(os.path.join(OUT, "page_text.txt"), "w", encoding="utf-8") as f:
            f.write(await page.inner_text("body"))
        with open(os.path.join(OUT, "page.html"), "w", encoding="utf-8") as f:
            f.write(await page.content())
        await page.screenshot(path=os.path.join(OUT, "page.png"), full_page=True)

        today = datetime.now().strftime("%d/%m/%Y")
        container = await nav.find_day_container(page, today)
        if container is not None and await container.count() > 0:
            html = await container.evaluate("e => e.outerHTML")
            with open(os.path.join(OUT, "today_container.html"), "w", encoding="utf-8") as f:
                f.write(html)
            print("Saved today_container.html")
        else:
            print(f"No container found for {today}.")
        print(f"Done. See the {OUT}/ folder.")
    finally:
        await nav.stop()


if __name__ == "__main__":
    asyncio.run(main())
