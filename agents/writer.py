import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

class Writer:
    def __init__(self):
        self.creds_path = os.getenv('GOOGLE_SERVICE_ACCOUNT_PATH', 'auth/google_service_account.json')
        self.folder_id = os.getenv('GDRIVE_FOLDER_ID')
        self.parent_email = os.getenv('PARENT_EMAIL')
        
        if not os.path.exists(self.creds_path):
            raise Exception(f"Service account key not found at {self.creds_path}")
            
        self.creds = service_account.Credentials.from_service_account_file(
            self.creds_path, 
            scopes=['https://www.googleapis.com/auth/drive', 'https://www.googleapis.com/auth/spreadsheets']
        )
        self.drive_service = build('drive', 'v3', credentials=self.creds)
        self.sheets_service = build('sheets', 'v4', credentials=self.creds)

    def _get_or_create_spreadsheet(self, student_name):
        file_name = f"{student_name} - שיעורי בית"
        
        # Search for existing spreadsheet in the folder
        query = f"name = '{file_name}' and '{self.folder_id}' in parents and mimeType = 'application/vnd.google-apps.spreadsheet' and trashed = false"
        results = self.drive_service.files().list(q=query, spaces='drive', fields='files(id, name)').execute()
        files = results.get('files', [])
        
        if files:
            return files[0]['id']
            
        # Create new spreadsheet using DRIVE API (Bypasses Sheets API creation 403)
        file_metadata = {
            'name': file_name,
            'mimeType': 'application/vnd.google-apps.spreadsheet',
            'parents': [self.folder_id]
        }
        file = self.drive_service.files().create(body=file_metadata, fields='id').execute()
        spreadsheet_id = file.get('id')
        
        # Share with all emails
        emails_to_share = []
        if self.parent_email: emails_to_share.append(self.parent_email)
        
        additional = os.getenv('ADDITIONAL_EMAILS', '')
        if additional:
            emails_to_share.extend([e.strip() for e in additional.split(',') if e.strip()])

        for email in emails_to_share:
            try:
                user_permission = {
                    'type': 'user',
                    'role': 'writer',
                    'emailAddress': email
                }
                self.drive_service.permissions().create(fileId=spreadsheet_id, body=user_permission, fields='id').execute()
            except Exception as e:
                print(f"Failed to share with {email}: {e}")

        # Set RTL and Freeze first row (Initial setup)
        batch_update_request = {
            'requests': [
                {
                    'updateSheetProperties': {
                        'properties': {
                            'sheetId': 0,
                            'rightToLeft': True,
                            'gridProperties': {'frozenRowCount': 1}
                        },
                        'fields': 'rightToLeft,gridProperties.frozenRowCount'
                    }
                },
                {
                    'updateCells': {
                        'rows': [{'values': [{'userEnteredValue': {'stringValue': 'תאריך'}}]}],
                        'fields': 'userEnteredValue',
                        'start': {'sheetId': 0, 'rowIndex': 0, 'columnIndex': 0}
                    }
                }
            ]
        }
        self.sheets_service.spreadsheets().batchUpdate(spreadsheetId=spreadsheet_id, body=batch_update_request).execute()
        
        return spreadsheet_id

    def update_homework(self, student_name, homework_list):
        """
        Convenience method to write a list of homework items directly.
        Used by force_sync_sheets.py or other manual tools.
        """
        # Convert list to a delta-like structure
        delta_result = {
            "date": homework_list[0]['date'] if homework_list else datetime.now().strftime('%Y-%m-%d'),
            "changes": [
                {
                    "subject": item['subject'],
                    "status": "NEW",
                    "new_text": item['homework_text'],
                    "confidence": item.get('confidence', 'high')
                } for item in homework_list
            ]
        }
        return self.update_sheet(student_name, delta_result)

    def update_sheet(self, student_name, delta_result):
        try:
            spreadsheet_id = self._get_or_create_spreadsheet(student_name)
        except Exception as e:
            print(f"FAILED to get/create spreadsheet for {student_name}: {e}")
            raise
        
        # Get current sheet data
        try:
            sheet_data = self.sheets_service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range='A1:Z100').execute()
            values = sheet_data.get('values', [[]])
        except Exception as e:
            print(f"FAILED to read sheet data (Spreadsheet ID: {spreadsheet_id}): {e}")
            if "permission" in str(e).lower():
                print("HINT: The service account may not have permission to access this sheet.")
            raise
        
        headers = values[0] if values else []
        if not headers:
            headers = ['תאריך']
            
        # Map headers to column indices
        col_map = {header: i for i, header in enumerate(headers)}
        
        # Map dates to row indices
        row_map = {row[0]: i for i, row in enumerate(values) if row}
        
        current_date = delta_result['date']
        if current_date not in row_map:
            row_idx = len(values)
            row_map[current_date] = row_idx
            # Add new row with date in col A
            update_body = {'values': [[current_date]]}
            try:
                self.sheets_service.spreadsheets().values().update(
                    spreadsheetId=spreadsheet_id, 
                    range=f'A{row_idx + 1}', 
                    valueInputOption='USER_ENTERED', 
                    body=update_body
                ).execute()
            except Exception as e:
                print(f"FAILED to add new date row for {current_date}: {e}")
                raise
        else:
            row_idx = row_map[current_date]

        requests = []
        new_columns = []
        
        for change in delta_result['changes']:
            if change['status'] in ['NEW', 'CHANGED']:
                subject = change['subject']
                
                # Find or create column
                if subject not in col_map:
                    col_idx = len(headers)
                    headers.append(subject)
                    col_map[subject] = col_idx
                    new_columns.append(subject)
                    # Write header
                    requests.append({
                        'updateCells': {
                            'rows': [{'values': [{'userEnteredValue': {'stringValue': subject}}]}],
                            'fields': 'userEnteredValue',
                            'start': {'sheetId': 0, 'rowIndex': 0, 'columnIndex': col_idx}
                        }
                    })
                else:
                    col_idx = col_map[subject]
                
                # Set color
                color = {"red": 0.56, "green": 0.93, "blue": 0.56} # Light Green #90EE90
                if change.get('confidence') == 'low':
                    color = {"red": 1.0, "green": 0.84, "blue": 0.0} # Gold/Yellow #FFD700
                
                requests.append({
                    'updateCells': {
                        'rows': [{
                            'values': [{
                                'userEnteredValue': {'stringValue': change['new_text']},
                                'userEnteredFormat': {
                                    'backgroundColor': color
                                }
                            }]
                        }],
                        'fields': 'userEnteredValue,userEnteredFormat.backgroundColor',
                        'start': {'sheetId': 0, 'rowIndex': row_idx, 'columnIndex': col_idx}
                    }
                })

        if requests:
            try:
                self.sheets_service.spreadsheets().batchUpdate(spreadsheetId=spreadsheet_id, body={'requests': requests}).execute()
            except Exception as e:
                print(f"FAILED batchUpdate for spreadsheet {spreadsheet_id}: {e}")
                raise
            
        return {
            "status": "success",
            "sheet_url": f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit",
            "new_columns": new_columns
        }

if __name__ == "__main__":
    # Test with mock delta
    writer = Writer()
    mock_delta = {
        "student_id": "student_001",
        "date": "2026-05-04",
        "has_changes": True,
        "changes": [
            {
                "subject": "גאוגרפיה",
                "status": "NEW",
                "new_text": "עמ' 46 שאלה 1",
                "confidence": "high"
            }
        ]
    }
    try:
        res = writer.update_sheet("לבקוביץ אביב אליזבת", mock_delta)
        print(json.dumps(res, indent=2))
    except Exception as e:
        print(f"Test failed: {e}")
