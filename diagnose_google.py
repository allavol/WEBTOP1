import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

def diagnose():
    creds_path = 'auth/google_service_account.json'
    folder_id = os.getenv('GDRIVE_FOLDER_ID')
    
    creds = service_account.Credentials.from_service_account_file(
        creds_path, 
        scopes=['https://www.googleapis.com/auth/drive', 'https://www.googleapis.com/auth/spreadsheets']
    )
    
    print("--- Testing Google Drive API ---")
    try:
        drive = build('drive', 'v3', credentials=creds)
        results = drive.files().list(q=f"'{folder_id}' in parents", fields="files(id, name)").execute()
        print(f"SUCCESS: Found {len(results.get('files', []))} files in the folder.")
    except Exception as e:
        print(f"FAILED Drive API: {e}")

    print("\n--- Testing Google Sheets API ---")
    try:
        sheets = build('sheets', 'v4', credentials=creds)
        # Try to just create a dummy sheet in the service account's own drive
        body = {'properties': {'title': 'Test Sheet'}}
        res = sheets.spreadsheets().create(body=body).execute()
        print(f"SUCCESS: Created spreadsheet with ID {res.get('spreadsheetId')}")
    except Exception as e:
        print(f"FAILED Sheets API: {e}")

if __name__ == "__main__":
    diagnose()
