import json
from datetime import datetime

from agents.writer import Writer
from agents.notifier import Notifier


def _sheet_url(spreadsheet_id: str) -> str:
    return f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit"


def _get_row_for_date(values: list[list[str]], target_date: str) -> int | None:
    # Col A = date
    for i, row in enumerate(values[1:], start=1):
        if row and str(row[0]).strip() == target_date:
            return i
    return None


def _extract_homework(values: list[list[str]], row_idx: int) -> list[dict]:
    headers = values[0] if values else []
    row = values[row_idx] if row_idx < len(values) else []

    changes = []
    for col_idx in range(1, len(headers)):
        subject = str(headers[col_idx]).strip()
        if not subject:
            continue
        cell = str(row[col_idx]).strip() if col_idx < len(row) else ""
        if not cell:
            continue
        changes.append({"subject": subject, "status": "NEW", "new_text": cell})
    return changes


def send_today(target_date: str | None = None):
    # Default: today in YYYY-MM-DD (matches what Writer writes)
    if not target_date:
        target_date = datetime.now().strftime("%Y-%m-%d")

    import os
    students_path = os.getenv("STUDENTS_JSON_PATH", "config/students.json")
    with open(students_path, "r", encoding="utf-8") as f:
        students = json.load(f)["students"]

    w = Writer()
    n = Notifier()

    for s in students:
        student_name = s["name"]
        spreadsheet_id = w._get_or_create_spreadsheet(student_name)
        url = _sheet_url(spreadsheet_id)

        sheet_data = w.sheets_service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range="A1:Z1000",
        ).execute()
        values = sheet_data.get("values", [[]])

        row_idx = _get_row_for_date(values, target_date)
        if row_idx is None:
            # No row yet: link only
            n.send_link_only(student_name.split()[-1], url)
            continue

        changes = _extract_homework(values, row_idx)
        delta = {"changes": changes}
        n.send_homework_notification(student_name, target_date, delta, url)


if __name__ == "__main__":
    send_today()

