import asyncio
from datetime import datetime
from agents.desktop_navigator import DesktopNavigator
from agents.analyzer import Analyzer
from agents.notifier import Notifier

class Orchestrator:
    def __init__(self):
        self.nav = DesktopNavigator()
        self.analyzer = Analyzer()
        self.notifier = Notifier()

    async def run_pipeline(self):
        print(f"🚀 Starting Homework Pipeline (Ultimate Simulation) at {datetime.now()}")
        try:
            results = await self.nav.run_smart_simulation()
            for res in results:
                name = res.get('student_name', 'Unknown')
                if res['status'] == 'success':
                    print(f"🆕 Processing {name}...")
                    analysis = self.analyzer.analyze(
                        student_id=name,
                        screenshot_path=res['screenshot_path'],
                        today_date=datetime.now().strftime('%d/%m/%Y')
                    )
                    if analysis:
                        print(f"📢 Notifying for {name}...")
                        msg = f"📚 Homework Update for {name}:\n{analysis}"
                        self.notifier.send_message(msg)
                else:
                    print(f"⚠️ Not found: {name}")
        except Exception as e:
            print(f"❌ Failed: {e}")
            import traceback
            traceback.print_exc()
        finally:
            await self.nav.stop()
            print(f"🏁 Finished at {datetime.now()}")

if __name__ == "__main__":
    orchestrator = Orchestrator()
    asyncio.run(orchestrator.run_pipeline())
