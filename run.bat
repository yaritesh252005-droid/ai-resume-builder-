@echo off
echo 🚀 AI Resume Screening System
echo ==============================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Run setup if first time
if not exist "resume_database.json" (
    echo 📦 First time setup...
    python setup.py
    echo.
)

REM Run the main application
echo 🎯 Starting AI Resume Screening System...
python main.py

pause