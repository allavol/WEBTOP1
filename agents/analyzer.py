import os
import json
import base64
import requests
from dotenv import load_dotenv
import anthropic

load_dotenv(os.getenv("CREDENTIALS_ENV_PATH", "config/credentials.env"))

class Analyzer:
    def __init__(self):
        self.use_cloud = os.getenv('USE_CLOUD_LLM', 'false').lower() == 'true'
        self.ollama_model = os.getenv('OLLAMA_MODEL', 'moondream')
        self.anthropic_key = os.getenv('ANTHROPIC_API_KEY')
        
        # Load predefined subjects
        self.subjects = []
        subjects_path = 'config/subjects.json'
        if os.path.exists(subjects_path):
            with open(subjects_path, 'r', encoding='utf-8') as f:
                self.subjects = json.load(f).get('common_subjects', [])

    def _encode_image(self, image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def analyze(self, student_id, screenshot_path, today_date):
        subjects_hint = ", ".join(self.subjects)
        prompt = f"""You are analyzing a screenshot from an Israeli school management platform (Webtop).
The page shows a student's schedule with homework assignments.
The interface is in Hebrew and reads right-to-left.

IMPORTANT: The current date is {today_date}. Focus ONLY on rows for this date.

KNOWN SUBJECTS (use these for mapping if they appear):
{subjects_hint}

EXTRACTION RULES:
1. Extract the class name from the 'מקצוע' (Subject) column.
2. Extract the homework text EXCLUSIVELY from the 'שיעורי בית' (Homework) column.
3. DO NOT include text from 'נושא שיעור' (Lesson Topic) or any other columns.
4. If the 'שיעורי בית' column is empty or contains "טרם הוזנו נתונים", SKIP that row.
5. Capture ALL lines of text within the homework cell exactly as they appear (preserve newlines).

Return a JSON object with this exact structure:
{{
  "date": "{today_date}",
  "homework": [
    {{
      "subject": "subject name in Hebrew",
      "homework_text": "text from שיעורי בית with \n for newlines",
      "confidence": "high or low"
    }}
  ]
}}"""

        if self.use_cloud:
            return self._analyze_anthropic(screenshot_path, prompt)
        else:
            return self._analyze_ollama(screenshot_path, prompt)

    def _analyze_ollama(self, screenshot_path, prompt):
        print(f"Analyzing with Ollama ({self.ollama_model})...")
        image_base64 = self._encode_image(screenshot_path)
        
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": self.ollama_model,
            "prompt": prompt,
            "stream": False,
            "images": [image_base64],
            "format": "json"
        }
        
        try:
            response = requests.post(url, json=payload, timeout=600)
            response.raise_for_status()
            result = response.json()
            return json.loads(result['response'])
        except Exception as e:
            print(f"Ollama analysis failed: {e}")
            return None

    def _analyze_anthropic(self, screenshot_path, prompt):
        print("Analyzing with Anthropic Claude...")
        if not self.anthropic_key:
            print("Error: ANTHROPIC_API_KEY not set.")
            return None
            
        client = anthropic.Anthropic(api_key=self.anthropic_key)
        image_base64 = self._encode_image(screenshot_path)
        
        try:
            message = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": image_base64,
                                },
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ],
                    }
                ],
            )
            # Extract JSON from response
            text = message.content[0].text if message.content else ""
            # Find JSON block if it exists
            if "{" in text:
                start = text.find("{")
                end = text.rfind("}") + 1
                return json.loads(text[start:end])
            return None
        except Exception as e:
            print(f"Anthropic analysis failed: {e}")
            return None

if __name__ == "__main__":
    # Test block
    import sys
    if len(sys.argv) > 1:
        path = sys.argv[1]
        analyzer = Analyzer()
        result = analyzer.analyze("test", path, "04/05/2026")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("Usage: python analyzer.py <path_to_screenshot>")
