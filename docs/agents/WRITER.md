# Writer Agent (The Scribe)

## Overview
The Writer handles the persistent storage of homework data in the cloud.

## Responsibilities
- **Google Sheets Management**: Automatically creates and updates spreadsheets in a shared Google Drive folder.
- **RTL Formatting**: Sets the sheet direction to Right-to-Left for Hebrew convenience.
- **Dynamic Columns**: Adds new columns automatically when a new school subject is detected.
- **Conditional Formatting**: Colors cells Green (high confidence) or Yellow (low confidence).

## Implementation Details
- **Engine**: Google Sheets API v4 / Google Drive API v3.
- **Authentication**: Service Account JSON.
- **File**: `agents/writer.py`
