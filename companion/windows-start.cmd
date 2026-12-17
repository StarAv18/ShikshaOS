@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not "%~1"=="" exit /b 1
where py >nul 2>&1
if errorlevel 1 goto missing
py -3.12 -c "import tkinter" || goto missing
py -3.12 desktop.py
if errorlevel 1 goto failed
exit /b 0
:missing
echo Python 3.12 with Tk and the Python launcher is required.
echo You can also open dist\index.html in the project folder for browser practice.
pause
exit /b 2
:failed
echo Desktop tutor could not run. No packages were installed.
pause
exit /b 1
