@echo off
chcp 65001 >nul
cd /d "%~dp0..\.."
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
call .venv\Scripts\activate.bat
set "TEMP=%CD%\.tmp"
set "TMP=%CD%\.tmp"
cd software\desktop
python -m faceattend_desktop.app --server http://127.0.0.1:8000 --camera 0
if errorlevel 1 pause
