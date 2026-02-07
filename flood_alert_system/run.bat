@echo off
REM Flood Risk Alert System - Windows Startup Script

echo.
echo ====================================
echo Flood Risk Alert System - Startup
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Checking Python installation...
python --version

echo.
echo [2/4] Installing/Updating dependencies...
echo.
pip install -r requirements.txt

echo.
echo [3/4] Starting Flask server...
echo.

REM Set Flask environment variables
set FLASK_APP=app.py
set FLASK_ENV=development

REM Run Flask
python app.py

echo.
echo Server stopped.
pause
