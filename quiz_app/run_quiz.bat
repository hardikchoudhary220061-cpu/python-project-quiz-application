@echo off
cd /d "%~dp0"
echo Starting QuizMaster Pro...
python main.py
if errorlevel 1 (
    echo.
    echo ERROR: Something went wrong. See above for details.
    pause
)
