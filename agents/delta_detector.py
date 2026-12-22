import os
import json
from datetime import datetime

class DeltaDetector:
    def __init__(self):
        self.cache_dir = 'state/homework_cache'
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
            
    def _get_cache_path(self, student_id):
        return os.path.join(self.cache_dir, f"{student_id}.json")

    def _load_cache(self, student_id):
        path = self._get_cache_path(student_id)
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def _save_cache(self, student_id, homework_list):
        path = self._get_cache_path(student_id)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(homework_list, f, indent=2, ensure_ascii=False)

    def detect_changes(self, student_id, current_homework, current_date):
        previous_homework = self._load_cache(student_id)
        changes = []
        has_changes = False
        
        # Ensure dates are normalized for comparison
        prev_index = {(r.get('subject'), r.get('date')): r for r in previous_homework if isinstance(r, dict)}
        updated_cache = list(previous_homework)
        updated_index = {(r.get('subject'), r.get('date')): r for r in updated_cache if isinstance(r, dict)}
        
        for item in current_homework:
            subject = item['subject']
            # Default to current_date if LLM doesn't provide one
            item_date = item.get('date', current_date) 
            
            match = prev_index.get((subject, item_date))
            
            if not match:
                # NEW
                changes.append({
                    "subject": subject,
                    "status": "NEW",
                    "old_text": None,
                    "new_text": item['homework_text'],
                    "confidence": item.get('confidence', 'high'),
                    "date": item_date
                })
                has_changes = True
                new_rec = {
                    "subject": subject,
                    "homework_text": item['homework_text'],
                    "date": item_date,
                    "teacher": item.get('teacher', ''),
                    "last_updated": datetime.now().isoformat()
                }
                updated_cache.append(new_rec)
                updated_index[(subject, item_date)] = new_rec
            elif match['homework_text'] != item['homework_text']:
                # CHANGED
                changes.append({
                    "subject": subject,
                    "status": "CHANGED",
                    "old_text": match['homework_text'],
                    "new_text": item['homework_text'],
                    "confidence": item.get('confidence', 'high'),
                    "date": item_date
                })
                has_changes = True
                # Update match in cache
                r = updated_index.get((subject, item_date))
                if r is not None:
                    r['homework_text'] = item['homework_text']
                    r['last_updated'] = datetime.now().isoformat()
            else:
                # UNCHANGED
                changes.append({
                    "subject": subject,
                    "status": "UNCHANGED",
                    "old_text": item['homework_text'],
                    "new_text": item['homework_text'],
                    "confidence": item.get('confidence', 'high'),
                    "date": item_date
                })

        return {
            "student_id": student_id,
            "date": current_date,
            "has_changes": has_changes,
            "changes": changes,
            "updated_cache": updated_cache  # Return this so orchestrator can commit it later
        }

    def commit_changes(self, student_id, updated_cache):
        """Only call this after successful write to Google Sheets"""
        self._save_cache(student_id, updated_cache)
        return True

if __name__ == "__main__":
    # Unit test with mock data
    detector = DeltaDetector()
    mock_current = [
        {
            "subject": "גאוגרפיה",
            "homework_text": "עמ' 46 שאלה 1",
            "confidence": "high"
        }
    ]
    result = detector.detect_changes("test_student", mock_current, "2026-05-04")
    print(json.dumps(result, indent=2, ensure_ascii=False))
