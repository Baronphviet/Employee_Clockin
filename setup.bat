@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
set "PYTHONUTF8=1"
set "ROOT=%~dp0"
rem === Giu moi thu tren cung o dia voi du an (tranh lam day o C) ===
if not exist "%ROOT%.tmp" mkdir "%ROOT%.tmp"
set "TEMP=%ROOT%.tmp"
set "TMP=%ROOT%.tmp"
set "PIP_CACHE_DIR=%ROOT%.pipcache"
set "PYTHONDONTWRITEBYTECODE="
set "LOG=%ROOT%setup_log.txt"
echo === FaceAttend-IoT: cai dat moi truong === > "%LOG%"
echo === FaceAttend-IoT: cai dat moi truong ===
echo Thu muc: %ROOT%

set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY where py >nul 2>nul && set "PY=py -3"
if not defined PY (
  echo Khong tim thay Python. Cai Python 3.9+ tu python.org, tich "Add to PATH".
  pause & exit /b 1
)
%PY% --version >> "%LOG%" 2>&1
%PY% --version

if not exist .venv\Scripts\python.exe (
  echo [1/4] Tao moi truong ao .venv ...
  %PY% -m venv .venv >> "%LOG%" 2>&1
  if errorlevel 1 ( type "%LOG%" & echo LOI: khong tao duoc .venv & pause & exit /b 1 )
)
set "VPY=%ROOT%.venv\Scripts\python.exe"

echo [2/4] Cap nhat pip ...
"%VPY%" -m pip install --upgrade "pip<25" >> "%LOG%" 2>&1
"%VPY%" -m pip --version >> "%LOG%" 2>&1

echo [3/4] Cai thu vien (opencv, fastapi...) - mat vai phut ...
"%VPY%" -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 (
  echo.
  type "%LOG%"
  echo.
  echo LOI cai thu vien - chi tiet o tren va trong setup_log.txt
  pause & exit /b 1
)

echo [4/4] Kiem tra model AI ...
"%VPY%" scripts\download_models.py >> "%LOG%" 2>&1
"%VPY%" -c "import cv2, fastapi, numpy; print('OK: opencv', cv2.__version__, '| fastapi', fastapi.__version__)" >> "%LOG%" 2>&1
type "%LOG%" | findstr /C:"OK:" /C:"Successfully installed"
echo SETUP_DONE >> "%LOG%"
echo.
echo Xong! Chay run_server.bat roi run_desktop.bat
pause
