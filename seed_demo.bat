@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
call .venv\Scripts\activate.bat
cd server
echo Tao du lieu mau (5 nhan vien + 10 ngay cham cong)...
python seed_demo.py
pause
