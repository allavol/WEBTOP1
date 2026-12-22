# Navigator Agent (The Eyes)

## Overview
The Navigator is responsible for all browser-based interactions with the Webtop platform. It acts as the "eyes" of the system.

## Responsibilities
- **Automatic Login**: Detects expired sessions and automatically logs in using `WEBTOP_USER` and `WEBTOP_PASS` from the environment. Updates `auth/session.pkl` with fresh cookies.
- **Student Selection**: Dynamically identifies and clicks the student selection dropdown to switch between multiple children sharing the same profile URL.
- **Targeted Capture**: Identifies the homework table container and captures only that specific area to reduce noise for the AI Analyzer.
- **RTL Support**: Handles the Hebrew (Right-to-Left) interface layout correctly.

## Implementation Details
- **Engine**: Playwright (Headless Chromium).
- **File**: `agents/navigator.py`
- **Output**: Screenshots saved to `screenshots/student_id/`.
