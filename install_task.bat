@echo off
rem Runs run_once.bat every 60 minutes from 14:00 for 6.5 hours (14:00 to 20:30).
rem The task runs only while you are logged in, because the browser window is visible.
schtasks /Create /TN "WebtopHomework" /SC DAILY /ST 14:00 /RI 60 /DU 06:30 /F /TR "\"%~dp0run_once.bat\""
pause
