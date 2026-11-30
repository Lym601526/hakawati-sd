@echo off
title Hakawati SD launcher
set "HK_ROOT=%~dp0.."
set "HK_LOG=%USERPROFILE%\hakawati-setup.log"
echo Hakawati SD launcher %date% %time%> "%HK_LOG%"
echo Hakawati SD launcher. Log file: %HK_LOG%
if not exist "%~dp0run_core.bat" echo run_core.bat is missing. Extract the whole ZIP first.
if not exist "%~dp0run_core.bat" goto :end
"%SystemRoot%\System32\find.exe" /v "" < "%~dp0run_core.bat" > "%TEMP%\hk_run.bat"
call "%TEMP%\hk_run.bat"
:end
echo.
echo Done. If something went wrong, the log is here: %HK_LOG%
pause
