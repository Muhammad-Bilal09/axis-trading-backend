@echo off
setlocal

echo ============================================================
echo APS Market Intelligence - One-Click Report Generator
echo ============================================================
echo.

cd /d "%~dp0"

set CSV=input\test.csv

if not exist "%CSV%" (
  echo [ERROR] Missing input\test.csv
  echo Please place your CSV in the input folder.
  pause
  exit /b 1
)

echo [INFO] Found input file: test.csv
echo [INFO] Starting processing...
echo.

where py >nul 2>nul
if %errorlevel%==0 (
  echo [INFO] Using Python launcher (py)
  py -m engine.aps_pipeline "%CSV%"
  goto END
)

where python >nul 2>nul
if %errorlevel%==0 (
  echo [INFO] Using Python directly
  python -m engine.aps_pipeline "%CSV%"
  goto END
)

echo [ERROR] Python not found!
echo Please install Python 3.8+ and add it to PATH.
pause
exit /b 1

:END
echo.
echo ============================================================
echo ✓ PROCESSING COMPLETE
echo ============================================================
echo.
pause
