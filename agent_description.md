# Agent Roles & Descriptions

This document outlines the specialized roles of each agent within the Webtop Homework Tracker ecosystem.

## 1. Navigator (The Eyes)
**File**: `agents/navigator.py`
- **Role**: Browser Automation & Visual Capture.
- **Responsibility**: Authenticates with the Webtop platform, navigates to specific student cards, selects students from the dropdown, and ensures the homework table is fully rendered before capturing a high-resolution screenshot.
- **Key Tech**: Playwright, Python.

## 2. Analyzer (The Brain)
**File**: `agents/analyzer.py`
- **Role**: Computer Vision & Data Extraction.
- **Responsibility**: Processes raw screenshots using a Vision LLM (Qwen2.5-VL or Claude). It understands Hebrew, identifies table structures, and converts visual homework rows into structured JSON data.
- **Key Tech**: Ollama (Local) / Anthropic (Cloud), Vision LLM.

## 3. Delta Detector (The Memory)
**File**: `agents/delta_detector.py`
- **Role**: State Management & Comparison.
- **Responsibility**: Maintains a local state of previously seen homework. It compares new data from the Analyzer with the cache to identify what has changed, what is new, and what remains the same.
- **Key Tech**: JSON-based state tracking.

## 4. Writer (The Scribe)
**File**: `agents/writer.py`
- **Role**: Cloud Document Management.
- **Responsibility**: Connects to Google Sheets via a Service Account. It creates/manages student-specific spreadsheets, dynamically adds columns for new subjects, and applies visual formatting (colors) to the cells.
- **Key Tech**: Google Sheets API, Google Drive API.

## 5. Notifier (The Messenger)
**File**: `agents/notifier.py`
- **Role**: Real-time Communication.
- **Responsibility**: Delivers formatted summaries of new or changed homework directly to your Telegram chat. It includes direct links to the relevant Google Sheets for quick access.
- **Key Tech**: Telegram Bot API.

## 6. Orchestrator (The Conductor)
**File**: `agents/orchestrator.py`
- **Role**: Mission Control & Scheduling.
- **Responsibility**: Manages the end-to-end lifecycle of the tracking mission. It enforces time windows, loops through multiple students, handles failures gracefully, and ensures data flows correctly between all other agents.
- **Key Tech**: Asyncio, Master Control Logic.
