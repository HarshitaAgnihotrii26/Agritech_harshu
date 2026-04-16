@echo off
REM Setup script for Crop Advisory System - Windows
REM This script sets up the development environment

echo ============================================
echo Crop Advisory System - Setup Script
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo [2/5] Installing dependencies...
pip install -r requirements.txt

echo [3/5] Creating database and migrations...
python manage.py makemigrations
python manage.py migrate

echo [4/5] Loading initial crop data...
python manage.py load_crops

echo.
echo ============================================
echo [5/5] Setup Complete!
echo ============================================
echo.
echo Next steps:
echo 1. Create superuser: python manage.py createsuperuser
echo 2. Start server: python manage.py runserver
echo 3. Access : http://localhost:8000
echo.
pause
