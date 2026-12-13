@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto deps
where py >nul 2>nul
if errorlevel 1 (
    python -m venv .venv || goto fail
) else (
    py -3 -m venv .venv || goto fail
)
:deps
"%PY%" -c "import cv2,numpy" >nul 2>nul
if errorlevel 1 (
    "%PY%" -m pip install -r requirements.txt || goto fail
)
"%PY%" windows\launch.py %*
if errorlevel 1 goto fail
exit /b 0
:fail
echo Verifiez Python 3 et votre connexion Internet.
pause
exit /b 1
