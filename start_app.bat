@echo off
REM ==================================================================
REM  Booking Check - double-click this file to open the app.
REM  The first time, it installs what the app needs (takes a few minutes).
REM  Keep this black window open while you use the app; close it to stop.
REM ==================================================================
title Booking Check
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" goto run

where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo  Python is not installed on this computer.
    echo  1. Go to https://www.python.org/downloads/ and install Python 3.11 or newer.
    echo  2. During installation, tick "Add python.exe to PATH".
    echo  3. Then double-click start_app.bat again.
    echo.
    pause
    exit /b 1
)

echo.
echo  First start: setting up Booking Check. This takes a few minutes, please wait...
echo.
python -m venv .venv || goto failed
".venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
".venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt || goto failed

:run
echo.
echo  Booking Check is starting. Your web browser will open in a few seconds.
echo  If it does not, open this address in your browser:  http://localhost:8501
echo.
echo  Keep this window open while you use the app. Close it to stop the app.
echo.
start "" cmd /c "timeout /t 6 >nul & start http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run app\streamlit_app.py --server.headless true
goto end

:failed
echo.
echo  Something went wrong during setup. Check your internet connection and try again.
echo  If it keeps failing, delete the ".venv" folder and double-click start_app.bat again.
pause

:end
