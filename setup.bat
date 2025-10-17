@echo off
echo ======================================
echo   eCourts Scraper Setup Script
echo ======================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from python.org
    pause
    exit /b 1
)

echo [OK] Python found
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

if %errorlevel% neq 0 (
    echo Error: Failed to create virtual environment
    pause
    exit /b 1
)

echo [OK] Virtual environment created
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing dependencies...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

echo [OK] Dependencies installed successfully
echo.

REM Create necessary directories
echo Creating output directories...
if not exist "output" mkdir output
if not exist "downloads" mkdir downloads

echo [OK] Directories created
echo.

echo ======================================
echo   Setup Complete!
echo ======================================
echo.
echo To get started:
echo   1. The virtual environment is already activated
echo   2. Run: python ecourts_scraper_enhanced.py --help
echo.
echo Example commands:
echo   python ecourts_scraper_enhanced.py --cnr "DLNW01-123456-2023"
echo   python ecourts_scraper_enhanced.py --causelist --today
echo.
echo To run tests:
echo   python test_scraper.py
echo.
echo To deactivate virtual environment later:
echo   deactivate
echo.
pause