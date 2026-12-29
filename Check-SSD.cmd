@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist "runtime\python.exe" goto missing
if not exist "portable.py" goto missing
"runtime\python.exe" -B "two_pc.py"
pause
exit /b
:missing
echo Extract beside Start-SSD.cmd / Extrais les fichiers a cote de Start-SSD.cmd
pause
exit /b 1
