@echo off
REM ─────────────────────────────────────────────────────────────
REM  run.bat  —  Activate venv and run the frame extractor
REM  Usage:
REM    run.bat                        (2 fps default)
REM    run.bat --fps 5
REM    run.bat --fps 10 --format png
REM    run.bat --every_n_sec 2
REM ─────────────────────────────────────────────────────────────

SET SCRIPT_DIR=%~dp0
SET VENV_PYTHON=%SCRIPT_DIR%venv\Scripts\python.exe
SET VENV_PIP=%SCRIPT_DIR%venv\Scripts\pip.exe

IF NOT EXIST "%VENV_PYTHON%" (
    echo [*] Virtual environment not found. Creating it...
    python -m venv "%SCRIPT_DIR%venv"
    echo [*] Installing dependencies...
    "%VENV_PIP%" install --quiet -r "%SCRIPT_DIR%requirements.txt"
    echo [OK] Setup complete!
    echo.
)

echo [*] Starting frame extractor...
"%VENV_PYTHON%" "%SCRIPT_DIR%extract_frames.py" %*
