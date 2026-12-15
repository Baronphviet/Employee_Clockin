@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
if not exist .venv (echo Chua cai dat, dang chay setup.bat... & call setup.bat)
call .venv\Scripts\activate.bat
set "TEMP=%~dp0.tmp"
set "TMP=%~dp0.tmp"
cd server
python seed_demo.py
start "" http://127.0.0.1:8000/
echo Server dang chay tai http://127.0.0.1:8000  (Web: /web  App: /m  Bo mach ao: /web/sim  API docs: /docs)
echo Nhan Ctrl+C de dung.
python -m uvicorn asgi:app --host 0.0.0.0 --port 8000
pause
