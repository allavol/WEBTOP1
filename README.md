# WEBTOP Homework Tracker (Generic Setup)

This project logs into **Webtop**, extracts **שיעורי בית**, writes them to a per-student **Google Sheet**, and sends a **Telegram** notification based on the sheet content.

## What each friend must provide

- Webtop username + password (or manual login)
- A Google **service account** JSON key file
- A Google Drive folder id (optional but recommended)
- Telegram bot token + chat id (optional)

## Quick start (Windows / PowerShell)

Create venv and install:

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install chromium
```

Copy configs:

- Copy `config/credentials.env.example` → `config/credentials.env` and fill values
- Copy `config/students.example.json` → `config/students.json` and fill students

Login once to save session cookies:

```bash
python login_once.py
```

Run the pipeline:

```bash
python -m agents.orchestrator
```

Send “today” Telegram messages **from the Google Sheet** (recommended test):

```bash
python send_today_from_sheet.py
```

## Making it generic (no code edits per friend)

You can point the app at friend-specific config files using env vars:

- `CREDENTIALS_ENV_PATH`: path to a `.env` file (default `config/credentials.env`)
- `STUDENTS_JSON_PATH`: path to the students JSON (default `config/students.json`)

Example:

```bash
$env:CREDENTIALS_ENV_PATH="config/credentials_friend1.env"
$env:STUDENTS_JSON_PATH="config/students_friend1.json"
python send_today_from_sheet.py
```

