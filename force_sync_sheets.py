import json
import os
from agents.writer import Writer

def force_sync():
    w = Writer()
    
    # Sync Aviv (Student 1)
    if os.path.exists('state/homework_cache/student_001.json'):
        with open('state/homework_cache/student_001.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Add today's date to each item for the writer
            for item in data:
                item['date'] = '2026-05-04'
            res = w.update_homework('לבקוביץ אביב אליזבת', data)
            print(f"Aviv sync result: {res['status']} - {res['sheet_url']}")

    # Sync Yonatan (Student 2)
    if os.path.exists('state/homework_cache/student_002.json'):
        with open('state/homework_cache/student_002.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            for item in data:
                item['date'] = '2026-05-04'
            res = w.update_homework('לבקוביץ יונתן', data)
            print(f"Yonatan sync result: {res['status']} - {res['sheet_url']}")

if __name__ == "__main__":
    force_sync()
