@echo off
REM Quick start script for Sign Language to Text System

echo.
echo ====================================================
echo Sign Language to Text - Quick Start
echo ====================================================
echo.

REM Check if virtual environment is activated
if not defined VIRTUAL_ENV (
    echo [!] Virtual environment not activated!
    echo [*] Activating virtual environment...
    call venv310\Scripts\activate.bat
)

echo [+] Virtual environment active: %VIRTUAL_ENV%

REM Check if model is trained
if not exist "models\gesture_model.h5" (
    echo.
    echo [!] Model not trained yet!
    echo.
    echo Next steps:
    echo 1. Collect gesture samples:
    echo    python manage.py collect_gestures list
    echo    python manage.py collect_gestures thumbs_up --samples 30
    echo    (Repeat for all 10 gestures)
    echo.
    echo 2. Train the model:
    echo    python manage.py train_model
    echo.
    echo 3. Run this script again
    echo.
    pause
    exit /b
)

echo [+] Model found and ready!
echo.
echo [*] Starting Django server...
echo [*] Open your browser to: http://localhost:8000/
echo.
echo Press Ctrl+C to stop the server
echo.

python manage.py runserver
