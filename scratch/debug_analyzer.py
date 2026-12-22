import sys
import os
sys.path.append(os.getcwd())
from agents.analyzer import Analyzer
import json

analyzer = Analyzer()
try:
    print("Testing Analyzer on latest screenshot...")
    res = analyzer.analyze("student_001", "screenshots/student_001/2026-05-05_14-49.png", "05/05/2026")
    print(json.dumps(res, indent=2))
except Exception as e:
    print(f"FAILED: {e}")
