@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
call .venv\Scripts\activate.bat
set "TEMP=%~dp0.tmp"
set "TMP=%~dp0.tmp"
echo === Unit test Python (server, desktop, firmware, ky nghe nguoc) ===
python -m pytest -v
where node >nul 2>nul && (echo === Unit test JavaScript (web, app) === & node --test "web/tests/*.test.js" "mobile/tests/*.test.js") || echo (Bo qua test JS: chua cai Node.js)
pause
