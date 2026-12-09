@echo off
setlocal
cd /d "%~dp0"

echo Checking Python virtual environment...
if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    py -m venv .venv
    if errorlevel 1 (
        echo Could not create virtual environment. Make sure Python 3 is installed and the Windows Python Launcher is available.
        pause
        exit /b 1
    )
)

echo Installing required packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Package installation failed. Check your internet connection and try again.
    pause
    exit /b 1
)

if "%ADMIN_PASSWORD%"=="" set "ADMIN_PASSWORD=PureVeggiesLocal!2026"
if "%SECRET_KEY%"=="" set "SECRET_KEY=replace-this-before-deployment"
if "%OTP_DEMO_MODE%"=="" set "OTP_DEMO_MODE=1"

echo Local admin password: %ADMIN_PASSWORD% (change this before any public deployment)\necho Starting PureVeggies...
".venv\Scripts\python.exe" app.py
pause
