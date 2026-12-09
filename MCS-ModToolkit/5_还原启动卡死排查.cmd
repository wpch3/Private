@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0\02_¹¤×÷Çø\scripts\run_boot_bisect.ps1" -Action restore
echo.
pause
