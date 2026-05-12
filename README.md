# PokerBear Assistant (Windows)

A safe Windows desktop AI assistant scaffold with voice input/output and consent-based clipboard reading.

## Features
- Chat with an AI model
- Speech-to-text (stubbed for local implementation)
- Text-to-speech with `pyttsx3`
- Optional clipboard read when explicitly enabled
- Safe local actions (`open_notepad`, `open_calculator`)

## Run from source
1. Install Python 3.11+
2. Install deps:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your API key:
   ```bat
   set OPENAI_API_KEY=your_key_here
   ```
4. Start app:
   ```bash
   python main.py
   ```

## Build installable Windows EXE
> Build this on a Windows machine.

1. Open Command Prompt in this project folder.
2. Run:
   ```bat
   build_windows.bat
   ```
3. Find the executable at:
   ```
   dist\PokerBearAssistant.exe
   ```

### Optional: create an installer (.msi/.exe)
If you want a click-through installer (Start Menu shortcut/uninstall entry), use **Inno Setup** or **WiX Toolset** and package `dist\PokerBearAssistant.exe`.

## Security Notes
- No clipboard hijacking or persistence behaviors.
- Clipboard access is read-only and user-controlled.
- Actions are allowlisted.
