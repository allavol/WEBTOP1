import json
import os
from agents.notifier import Notifier

def resend():
    n = Notifier()
    target_date = "2026-05-04"

    def looks_like_real_homework(text: str) -> bool:
        t = (text or "").strip()
        if not t:
            return False
        if "טרם הוזנו" in t:
            return False
        # Heuristics: allow common patterns like pages/questions, otherwise require meaningful length.
        if any(x in t for x in ["עמ", "עמ'", "עמוד", "שאלה", "עמ."]):
            return True
        has_digit = any(ch.isdigit() for ch in t)
        if has_digit and len(t) >= 6:
            return True
        return len(t) >= 20
    
    # Student 1 (אביב)
    url = "https://docs.google.com/spreadsheets/d/1I0zdHzn3c2ufDWAXWg6ZQWboLUf6DCTYR9reV0ki9w0/edit"
    if os.path.exists("state/homework_cache/student_001.json"):
        with open("state/homework_cache/student_001.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        changes = []
        for x in data:
            if x.get("date") != target_date:
                continue
            text = str(x.get("homework_text") or "").strip()
            if not looks_like_real_homework(text):
                continue
            changes.append({"subject": x.get("subject"), "status": "NEW", "new_text": text})
        delta = {"changes": changes}
        if n.send_homework_notification("לבקוביץ אביב אליזבת", target_date, delta, url):
            print("Sent notification for Aviv.")
        else:
            print("No message for Aviv (no homework).")
    else:
        print("No cache found for Aviv (student_001).")

    # Student 2 (יונתן)
    if os.path.exists("state/homework_cache/student_002.json"):
        with open("state/homework_cache/student_002.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        changes = []
        for x in data:
            if x.get("date") != target_date:
                continue
            text = str(x.get("homework_text") or "").strip()
            if not looks_like_real_homework(text):
                continue
            changes.append({"subject": x.get("subject"), "status": "NEW", "new_text": text})
        delta = {"changes": changes}
        # If no homework, still send link-only as requested.
        if changes:
            if n.send_homework_notification("לבקוביץ יונתן", target_date, delta, url):
                print("Sent notification for Yonatan.")
            else:
                print("No message for Yonatan (no homework).")
        else:
            n.send_link_only("יונתן", url)
            print("Sent link-only for Yonatan.")
    else:
        n.send_link_only("יונתן", url)
        print("Sent link-only for Yonatan (no cache).")

if __name__ == "__main__":
    resend()
