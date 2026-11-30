@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Hakawati SD - setup and launch
rem ---------------------------------------------------------------
rem  One-click setup + launch for Windows 10/11.
rem  First run: creates a private Python environment, installs everything (about 3-5 minutes).
rem  Next runs: opens the app in a few seconds.
rem ---------------------------------------------------------------
cd /d "%~dp0\.."
set "ROOT=%CD%"

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY goto :nopython

if not exist "%ROOT%\.venv\Scripts\python.exe" (
  echo [1/4] Creating private Python environment...
  %PY% -m venv "%ROOT%\.venv"
  if errorlevel 1 goto :fail
)
call "%ROOT%\.venv\Scripts\activate.bat"

if not exist "%ROOT%\.venv\hakawati_ready.txt" (
  echo [2/4] Installing packages - needs internet, a few minutes...
  python -m pip install --upgrade pip >nul
  python -m pip install -r "%ROOT%\requirements.txt" arabic-reshaper python-bidi imageio-ffmpeg
  if errorlevel 1 goto :fail
  echo [3/4] Preparing ffmpeg and fonts...
  python "%ROOT%\windows\prepare.py"
  if errorlevel 1 goto :fail
  echo ready> "%ROOT%\.venv\hakawati_ready.txt"
) else (
  echo [2/4] Packages already installed.
)

set "PYTHONUTF8=1"
set "PYTHONPATH=%ROOT%\windows;%ROOT%"

if not defined GEMINI_API_KEY (
  echo.
  echo Optional: natural AI voices need a free Gemini key from aistudio.google.com/apikey
  echo Paste it here and press Enter, or just press Enter to skip. It stays on this PC only for this window.
  set /p GEMINI_API_KEY=Gemini key ^(optional^): 
)

echo [4/4] Starting Hakawati SD... your browser will open at http://127.0.0.1:8765
echo Keep this window open while you work. Close it to stop the app.
python -m hakawati gui
goto :eof

:nopython
echo.
echo Python 3 was not found.
where winget >nul 2>nul
if not errorlevel 1 (
  echo Trying to install Python 3.12 with winget...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo.
  echo If it installed, CLOSE this window and double-click START_HAKAWATI.bat again.
) else (
  echo Install Python 3.12 from https://www.python.org/downloads/windows/
  echo IMPORTANT: tick "Add python.exe to PATH" in the installer, then run this file again.
)
pause
goto :eof

:fail
echo.
echo Something failed. Take a screenshot of this window and send it.
pause
