import asyncio
import json
import sys
import os
sys.path.append(os.getcwd())
from agents.navigator import Navigator

async def test_nav():
    nav = Navigator(debug=True)
    # Using a student URL from the config or a generic one
    test_url = "https://webtop.smartschool.co.il/Student_Card/11" 
    print(f"Testing navigation to {test_url}...")
    result = await nav.run("test_student", test_url, "לבקוביץ אביב אליזבת")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    asyncio.run(test_nav())
