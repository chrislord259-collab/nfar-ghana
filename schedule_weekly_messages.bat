@echo off
REM Creates a Windows scheduled task that runs run_weekly_job.bat every Monday at 06:00.
REM Your computer's clock should be on Ghana time (GMT). Remove it later with:
REM   schtasks /Delete /TN "GCI Weekly Farmer Messages" /F
cd /d "%~dp0"
schtasks /Create /F /SC WEEKLY /D MON /ST 06:00 /TN "GCI Weekly Farmer Messages" /TR "\"%~dp0run_weekly_job.bat\""
echo.
echo Done. The computer must be switched on (and online) on Monday morning for messages to go out.
pause
