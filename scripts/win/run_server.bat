@echo off
chcp 65001 >nul
cd /d "%~dp0..\.."
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
if not exist .venv (echo Chua cai dat, dang chay scripts\win\setup.bat... & call scripts\win\setup.bat)
call .venv\Scripts\activate.bat
set "TEMP=%CD%\.tmp"
set "TMP=%CD%\.tmp"
python software\server\seed_demo.py
start "" http://127.0.0.1:8000/
echo Server dang chay tai http://127.0.0.1:8000  (Web Admin: /web  API docs: /docs)
echo Nhan Ctrl+C de dung.
python -m uvicorn asgi:app --app-dir software\server --host 0.0.0.0 --port 8000
pause
