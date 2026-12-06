@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Google AI Pro Free Tier - Dashboard
if exist "_env.local.bat" call "_env.local.bat"

set "PY="
for %%P in (py.exe) do if not defined PY if exist "%%~$PATH:P" set "PY=py -3"
if not defined PY for %%P in (python.exe) do if not defined PY if exist "%%~$PATH:P" set "PY=python"
if not defined PY (
  echo [X] Python not found.
  echo     Install Python 3.10+ :  https://www.python.org/downloads/
  pause & exit /b 1
)

set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

echo ============================================================
echo   Google AI Pro Free Tier - local dashboard
echo ============================================================
echo   The browser will open automatically.
echo   Keep this window open while you use the dashboard.
echo   Press Ctrl+C here to stop the server.
echo ============================================================
echo.

%PY% "dashboard.py"
echo.
pause
