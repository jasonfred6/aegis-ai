@echo off
cd /d "%~dp0"
title AEGIS Learning Studio
python -m aegis
if errorlevel 1 pause
