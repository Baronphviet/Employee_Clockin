@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
call .venv\Scripts\activate.bat
set "TEMP=%~dp0.tmp"
set "TMP=%~dp0.tmp"
echo Gia lap ESP32-CAM: chup webcam moi 3 giay gui len server (Ctrl+C de dung)
python firmware\simulator\esp32_sim.py --webcam --device esp32cam-sim
pause
