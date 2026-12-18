@echo off
chcp 65001 >nul
cd /d "%~dp0..\.."
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
call .venv\Scripts\activate.bat
set "TEMP=%CD%\.tmp"
set "TMP=%CD%\.tmp"
echo === Unit test Python (server, desktop, firmware, ky nghe nguoc) ===
python -m pytest -v
where node >nul 2>nul && (echo === Unit test JavaScript (web) === & node --test "software/web/tests/*.test.js") || echo (Bo qua test JS: chua cai Node.js)
pause
