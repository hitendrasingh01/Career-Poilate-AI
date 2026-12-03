@echo off
setlocal
cd /d "%~dp0"
title Skill Passport AI - One Click Runner

echo.
echo ==============================================
echo   Skill Passport AI - One Click Runner
echo ==============================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    py -3 -m venv .venv
    if errorlevel 1 (
        python -m venv .venv
    )
    if errorlevel 1 (
        echo.
        echo Could not create virtual environment. Please install Python and tick "Add Python to PATH".
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"

echo.
echo Installing required packages...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo Required package installation failed. Check your internet connection and try again.
    pause
    exit /b 1
)

if exist "optional-requirements.txt" (
    echo.
    echo Installing optional AI and ML packages. The app can still run if this step fails.
    python -m pip install -r optional-requirements.txt
    if errorlevel 1 (
        echo Optional packages were skipped. Template AI and simple ML fallback will be used.
    )
)

echo.
echo Starting Skill Passport AI at http://127.0.0.1:5000
echo Keep this window open while using the app.
start "" powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Sleep -Seconds 3; Start-Process 'http://127.0.0.1:5000'"
python app.py

echo.
echo App stopped.
pause
