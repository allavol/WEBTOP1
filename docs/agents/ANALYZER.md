# Analyzer Agent (The Brain)

## Overview
The Analyzer is the intelligence layer of the system. It uses Vision LLMs to "read" the screenshots captured by the Navigator.

## Responsibilities
- **OCR & Understanding**: Translates the visual table into structured data.
- **Hebrew Comprehension**: Correctly identifies subjects and homework text in Hebrew.
- **Date Filtering**: Focuses only on the relevant dates requested by the user.
- **Confidence Scoring**: Flags data as "high" or "low" confidence based on text clarity.

## Implementation Details
- **Engine**: Ollama (Local qwen2.5vl:7b) or Anthropic Claude 3.5 Sonnet.
- **File**: `agents/analyzer.py`
- **Output**: Structured JSON data.
