# PokerBear Assistant (Windows)

A safe Windows desktop AI assistant scaffold with voice input/output and consent-based clipboard reading.

## Features
- Chat with an AI model
- Speech-to-text (stubbed for local implementation)
- Text-to-speech with `pyttsx3`
- Optional clipboard read when explicitly enabled
- Safe local actions (`open_notepad`, `open_calculator`)

## Setup
1. Install Python 3.11+
2. Create venv and install deps:
   ```bash
   pip install -r requirements.txt
   ```
3. Set env var:
   ```bash
   set OPENAI_API_KEY=your_key_here
   ```
4. Run:
   ```bash
   python main.py
   ```

## Security Notes
- No clipboard hijacking or persistence behaviors.
- Clipboard access is read-only and user-controlled.
- Actions are allowlisted.
