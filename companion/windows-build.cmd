@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
if not "%~1"=="" (
  echo Run this command without arguments. It never needs a key.
  exit /b 1
)
set "BUILD=%TEMP%\ShikshaOS-%RANDOM%-%RANDOM%"
if exist "%BUILD%" exit /b 1
mkdir "%BUILD%" || exit /b 1
set "PY=%BUILD%\env\Scripts\python.exe"
py -3.12 -m venv "%BUILD%\env" || goto fail
"%PY%" -m pip install --disable-pip-version-check --no-cache-dir pyinstaller==6.22.3 || goto fail
"%PY%" -m unittest discover -s companion || goto fail
"%PY%" companion\build_studio.py "%BUILD%\studio" || goto fail
"%PY%" companion\build_desktop.py "%BUILD%\tutor" --window || goto fail
echo The local builds passed. Keep each folder intact.
echo "%BUILD%\studio\ShikshaOS\ShikshaOS.exe"
echo "%BUILD%\tutor\ShikshaTutor\ShikshaTutor.exe"
echo Copy these folders out of temporary storage before cleanup.
echo Voice, Windows credential storage and cloud access are separate.
exit /b 0
:fail
echo Build incomplete. Do not distribute files in "%BUILD%".
exit /b 1
