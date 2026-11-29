@echo off
REM Sends this week's farm messages (SMS + calls). Used by Windows Task Scheduler every Monday 06:00.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run run_app.bat once first to set up Python.
  exit /b 1
)
".venv\Scripts\python.exe" weekly_job.py --send >> weekly_job.log 2>&1
