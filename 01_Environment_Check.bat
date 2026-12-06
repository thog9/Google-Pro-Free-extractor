@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Environment check and repair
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
echo   Environment check and repair
echo ============================================================
echo.
echo   This will:
echo     1. check Python
echo     2. install frida if missing
echo     3. locate adb ^(or download platform-tools^)
echo     4. find the emulator and its Google account
echo     5. check root / Play Store / Google One / billing module
echo.
echo   Fix mode is ON (--fix).
echo ============================================================
echo.

%PY% "pro_trials.py" --env --fix
echo.
echo ------------------------------------------------------------
echo   If it says "environment check passed", run:
echo     04_Start_Pro_Trial.bat
echo ------------------------------------------------------------
pause
