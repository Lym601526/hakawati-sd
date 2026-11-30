@echo off
setlocal EnableExtensions
chcp 65001 >nul
set "LOG=%HK_LOG%"
if not defined LOG set "LOG=%USERPROFILE%\hakawati-setup.log"
cd /d "%HK_ROOT%"
if errorlevel 1 goto :badroot
set "ROOT=%CD%"
echo Project folder: %ROOT%
echo Project folder: %ROOT%>> "%LOG%"
if not exist "%ROOT%\requirements.txt" goto :badroot

echo [1/5] Looking for Python 3.9 or newer...
set "PY="
for %%V in (3.12 3.11 3.10 3.13 3.9) do if not defined PY call :trypy "py -%%V"
if not defined PY call :trypy "py -3"
if not defined PY call :trypy "python"
if not defined PY goto :nopython
echo Using: %PY%
echo Using: %PY%>> "%LOG%"

if exist "%ROOT%\.venv\Scripts\python.exe" goto :havevenv
echo [2/5] Creating private Python environment...
%PY% -m venv "%ROOT%\.venv" >> "%LOG%" 2>&1
if errorlevel 1 goto :fail
:havevenv
set "VPY=%ROOT%\.venv\Scripts\python.exe"
if not exist "%VPY%" goto :fail

if exist "%ROOT%\.venv\hakawati_ready.txt" goto :ready
echo [3/5] Installing packages. Needs internet, 3 to 6 minutes. Please wait...
"%VPY%" -m pip install --upgrade pip >> "%LOG%" 2>&1
"%VPY%" -m pip install -r "%ROOT%\requirements.txt" arabic-reshaper python-bidi imageio-ffmpeg >> "%LOG%" 2>&1
if errorlevel 1 goto :fail
echo [4/5] Preparing ffmpeg and fonts...
"%VPY%" "%ROOT%\windows\prepare.py" >> "%LOG%" 2>&1
if errorlevel 1 goto :fail
echo ready> "%ROOT%\.venv\hakawati_ready.txt"
goto :launch
:ready
echo [3/5] Packages already installed.

:launch
set "PYTHONUTF8=1"
set "PYTHONPATH=%ROOT%\windows;%ROOT%"
if defined GEMINI_API_KEY goto :go
echo.
echo Optional: natural AI voices need a free Gemini key from aistudio.google.com/apikey
echo Paste it here and press Enter, or just press Enter to skip. It stays on this PC, only for this window.
set /p GEMINI_API_KEY=Gemini key, optional: 
:go
echo.
echo [5/5] Starting Hakawati SD. Your browser will open at http://127.0.0.1:8765
echo Keep this window open while you work. Close it to stop the app.
"%VPY%" -m hakawati gui >> "%LOG%" 2>&1
echo.
echo The app stopped. Exit code: %errorlevel%
if errorlevel 1 goto :fail
exit /b 0

:trypy
rem %~1 is a command such as py -3.12 ; it counts only if it really runs Python 3.9+
%~1 -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul
if not errorlevel 1 set "PY=%~1"
exit /b 0

:nopython
echo.
echo Python 3.9 or newer was not found. The Microsoft Store python shortcut does not count.
echo Python not found>> "%LOG%"
where winget >nul 2>nul
if errorlevel 1 goto :nowinget
echo Trying to install Python 3.12 with winget. Accept the prompts if any...
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
echo.
echo If the install finished, close this window and double-click START_HAKAWATI.bat again.
exit /b 1
:nowinget
echo Install Python 3.12 from https://www.python.org/downloads/windows/
echo IMPORTANT: tick Add python.exe to PATH in the installer, then run this file again.
exit /b 1

:badroot
echo.
echo Project files not found. Extract the whole ZIP first, then open windows\START_HAKAWATI.bat from the extracted folder.
echo bad root: %HK_ROOT%>> "%LOG%"
exit /b 1

:fail
echo.
echo Something failed. Last lines of the log:
echo ------------------------------------------
powershell -NoProfile -Command "Get-Content -Tail 25 -LiteralPath '%LOG%'" 2>nul
echo ------------------------------------------
echo Full log: %LOG%
echo Send me a screenshot of this window or that file.
exit /b 1
