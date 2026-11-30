@echo off
rem Hakawati SD launcher. Safe even if GitHub stripped the Windows line endings.
set "HK_ROOT=%~dp0.."
if exist "%TEMP%\hk_run.bat" del "%TEMP%\hk_run.bat"
powershell -NoProfile -Command "$n=[string][char]13+[char]10; $t=[IO.File]::ReadAllText('%~dp0run_core.bat') -replace '\r?\n',$n; [IO.File]::WriteAllText('%TEMP%\hk_run.bat',$t)"
if not exist "%TEMP%\hk_run.bat" copy /y "%~dp0run_core.bat" "%TEMP%\hk_run.bat" >nul
call "%TEMP%\hk_run.bat" "%HK_ROOT%"
