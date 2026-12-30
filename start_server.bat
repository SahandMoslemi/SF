@echo off
title My Games
cd /d "%~dp0"
requirements\.venv\Scripts\python.exe src\homepage\server.py %*
pause
