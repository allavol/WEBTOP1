import os
import requests
from dotenv import load_dotenv

load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

class Notifier:
    def __init__(self):
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')

    def send_message(self, message):
        """Simple wrapper for _send_telegram"""
        return self._send_telegram(message, parse_mode=None)

    def _format_date_ddmmyyyy(self, date_str: str) -> str:
        # Accept YYYY-MM-DD and return DD-MM-YYYY; otherwise return as-is.
        try:
            if isinstance(date_str, str) and len(date_str) == 10 and date_str[4] == "-" and date_str[7] == "-":
                yyyy, mm, dd = date_str.split("-")
                return f"{dd}-{mm}-{yyyy}"
        except Exception:
            pass
        return date_str

    def send_link_only(self, student_name, sheet_url):
        if not self.bot_token or not self.chat_id:
            print("Telegram credentials missing. Skipping notification.")
            return False
        name = (student_name or "").strip()
        message = f"{name}\n\n{sheet_url}" if name else sheet_url
        return self._send_telegram(message, parse_mode=None)
        
    def send_homework_notification(self, student_name, date, delta_result, sheet_url):
        if not self.bot_token or not self.chat_id:
            print("Telegram credentials missing. Skipping notification.")
            return False

        # User requirement (example):
        # שעורי בית אביב
        # 04-05-2026 גיאוגרפיה עמ 46 שאלה 1
        # עמוד 48 שאלה 1
        #
        # Link to the file
        date_fmt = self._format_date_ddmmyyyy(date)
        first_name = (student_name or "").split()[-1] if student_name else ""
        title = f"שעורי בית {first_name}".strip()

        blocks = [title] if title else []
        for change in delta_result.get('changes', []):
            if change.get('status') not in ['NEW', 'CHANGED']:
                continue

            text = str(change.get('new_text') or "").strip()
            if not text:
                continue

            # Skip rows like "טרם הוזנו נתונים"
            if "טרם הוזנו" in text:
                continue

            subject = str(change.get('subject') or "").strip()
            if not subject:
                continue

            lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
            if not lines:
                continue

            # Put date+subject+first homework line on the same line
            first_line = lines[0]
            rest = lines[1:]
            block = f"{date_fmt} {subject} {first_line}".strip()
            if rest:
                block += "\n" + "\n".join(rest)
            blocks.append(block)

        # If no homework, send only the file link (student name + link).
        if len(blocks) <= (1 if title else 0):
            return self.send_link_only(first_name or student_name, sheet_url)

        blocks.append("")
        blocks.append(sheet_url)
        message = "\n".join(blocks).strip()
        return self._send_telegram(message, parse_mode=None)

    def send_error(self, message):
        full_message = f"🔴 *Webtop Tracker Error*\n{message}"
        return self._send_telegram(full_message)

    def send_session_expired(self):
        message = "⚠️ *Webtop Session Expired*\nPlease run manually:\n`python login_once.py`"
        return self._send_telegram(message)

    def _send_telegram(self, message, parse_mode="Markdown"):
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
        }
        if parse_mode:
            payload["parse_mode"] = parse_mode
        try:
            response = requests.post(url, json=payload, timeout=20)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Failed to send Telegram message: {e}")
            return False

    def send_image(self, image_path, caption=None):
        if not self.bot_token or not self.chat_id:
            print("Telegram credentials missing. Skipping image notification.")
            return False
            
        url = f"https://api.telegram.org/bot{self.bot_token}/sendPhoto"
        try:
            with open(image_path, 'rb') as photo:
                files = {'photo': photo}
                data = {'chat_id': self.chat_id}
                if caption:
                    data['caption'] = caption
                
                response = requests.post(url, data=data, files=files, timeout=30)
                response.raise_for_status()
                return True
        except Exception as e:
            print(f"Failed to send Telegram photo: {e}")
            return False

if __name__ == "__main__":
    # Test notification
    notifier = Notifier()
    # Replace with your actual chat_id to test
    # notifier._send_telegram("Test message from Webtop Tracker")
    print("Notifier initialized. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in credentials.env to test.")
