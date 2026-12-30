@echo off
setlocal
cd /d "%~dp0"
title AEGIS Learning Studio - Separate Preview
if not defined LOCALAPPDATA exit /b 1
python -m aegis --db "%LOCALAPPDATA%\AEGIS AI Preview\preview.sqlite3"
if errorlevel 1 pause
