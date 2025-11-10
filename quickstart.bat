@echo off
REM RAG Q&A Agent - Quick Start Script for Windows

echo ================================
echo RAG Q&A Agent - Quick Start
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed
    exit /b 1
)

echo [OK] Python found

REM Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Check for .env file
if not exist .env (
    echo.
    echo Creating .env file from template...
    copy .env.example .env
    echo.
    echo WARNING: Please edit .env and add your GROQ_API_KEY
    echo.
    pause
)

REM Load documents
echo.
echo Loading documents into vector store...
python main.py --mode load

REM Success message
echo.
echo ================================
echo [OK] Setup complete!
echo ================================
echo.
echo To start using the agent:
echo.
echo 1. Interactive mode:
echo    python main.py --mode interactive
echo.
echo 2. Web UI:
echo    python main.py --mode ui
echo.
echo 3. Run evaluation:
echo    python evaluate.py
echo.
pause
