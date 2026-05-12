@echo off
setlocal

REM Build a single-file Windows executable for PokerBear Assistant.
REM Usage: double-click or run from cmd/PowerShell in repo root.

if "%OPENAI_API_KEY%"=="" (
  echo [WARN] OPENAI_API_KEY is not set. The app will start, but chat requests will fail until it is configured.
)

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist PokerBearAssistant.spec del /q PokerBearAssistant.spec

pyinstaller --noconfirm --clean --onefile --windowed --name PokerBearAssistant main.py

if errorlevel 1 (
  echo [ERROR] Build failed.
  exit /b 1
)

echo.
echo Build successful!
echo EXE output: dist\PokerBearAssistant.exe
endlocal
