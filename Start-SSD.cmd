@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python gui.py --portable) else (py -3 gui.py --portable)
if errorlevel 1 pause
