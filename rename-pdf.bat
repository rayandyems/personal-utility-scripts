@echo off
setlocal

set "REPO_ROOT=%~dp0"
set "VENV_PYTHON=%REPO_ROOT%.venv\Scripts\python.exe"

if not exist "%VENV_PYTHON%" (
    echo [Setup] Creating virtual environment and installing dependencies...
    python -m venv "%REPO_ROOT%.venv"
    if errorlevel 1 (
        echo [Error] Python 3.8+ was not found on PATH. Please install Python first.
        pause
        exit /b 1
    )
    "%REPO_ROOT%.venv\Scripts\pip.exe" install -r "%REPO_ROOT%requirements.txt"
)

"%VENV_PYTHON%" "%REPO_ROOT%workflow\rename_and_pdf.py"
