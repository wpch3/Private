@echo off
cd /d "%~dp0"
set "RECORD="
set /p "RECORD=Paste the full repair-record.json path, then press Enter: "
if not defined RECORD (
  echo No record path entered. Nothing was changed.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0\02_¹¤×÷Çø\scripts\run_duplicate_repair.ps1" -Rollback -RecordPath "%RECORD%"
echo.
pause
