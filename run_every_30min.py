import asyncio
from datetime import datetime, timedelta

from agents.orchestrator import Orchestrator


def _next_half_hour(after: datetime | None = None) -> datetime:
    now = after or datetime.now()
    minute = 0 if now.minute < 30 else 30
    candidate = now.replace(minute=minute, second=0, microsecond=0)
    if candidate <= now:
        candidate += timedelta(minutes=30)
    return candidate


async def main():
    orch = Orchestrator()

    # Wait until 14:00 local time, then run every 30 minutes (until 20:00).
    while True:
        now = datetime.now()
        start = now.replace(hour=14, minute=0, second=0, microsecond=0)
        end = now.replace(hour=20, minute=0, second=0, microsecond=0)
        if now < start:
            await asyncio.sleep((start - now).total_seconds())
            continue
        if now >= end:
            tomorrow = now + timedelta(days=1)
            start_tomorrow = tomorrow.replace(hour=14, minute=0, second=0, microsecond=0)
            await asyncio.sleep((start_tomorrow - now).total_seconds())
            continue

        # Align to the next 00/30 boundary to avoid drift.
        nxt = _next_half_hour(now)
        await orch.run_pipeline()
        await asyncio.sleep(max(1, (nxt - datetime.now()).total_seconds()))


if __name__ == "__main__":
    asyncio.run(main())

