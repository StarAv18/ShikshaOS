@echo off
setlocal
cd /d "%~dp0"
py -m unittest discover -s . || exit /b 1
py check_desktop.py || exit /b 1
py check_windows.py
exit /b %errorlevel%
