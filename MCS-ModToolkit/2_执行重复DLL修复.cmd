@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0\02_¹¤×÷Çø\scripts\run_duplicate_repair.ps1" -Apply
echo.
pause
