@echo off
REM Scripter - Quick Setup Script for Windows
REM This script helps you set up Scripter in one go

echo.
echo ========================================
echo   SCRIPTER - Quick Setup Script
echo ========================================
echo.

REM Check Python installation
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9 or higher from https://www.python.org/
    pause
    exit /b 1
)
python --version
echo.

REM Install dependencies
echo [2/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

REM Check for .env file
echo [3/5] Checking environment configuration...
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env >nul
    echo.
    echo ========================================
    echo   IMPORTANT: Configure Your API Key
    echo ========================================
    echo.
    echo A .env file has been created.
    echo Please edit it and add your OpenAI API key:
    echo.
    echo   1. Open .env in a text editor
    echo   2. Replace "sk-your-api-key-here" with your actual API key
    echo   3. Save the file
    echo.
    echo Get your API key from: https://platform.openai.com/api-keys
    echo.
    pause
    notepad .env
) else (
    echo .env file already exists
)
echo.

REM Test configuration
echo [4/5] Testing configuration...
python setup_and_test.py
echo.

REM Launch application
echo [5/5] Setup complete!
echo.
echo ========================================
echo   Ready to Launch Scripter
echo ========================================
echo.
echo Press any key to launch the application...
pause >nul

echo.
echo Launching Scripter...
echo The app will open in your browser at http://localhost:8501
echo.
echo Press Ctrl+C in this window to stop the application.
echo.

streamlit run app.py
