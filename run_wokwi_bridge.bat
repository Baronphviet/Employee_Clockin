@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
call .venv\Scripts\activate.bat
echo Cau noi Wokwi ^<-^> server FaceAttend (can chay run_server.bat truoc)
echo Topic phai giong TOPIC_ID trong firmware\wokwi\sketch.ino
python scripts\wokwi_bridge.py --topic faceattend-do81edp
pause
