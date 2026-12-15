@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem Đưa mã nguồn lên GitHub: https://github.com/XThuy-TXT/FaceAttend-IoT
rem Cần cài Git trước: https://git-scm.com/download/win (bấm Next đến hết)
where git >nul 2>nul || (echo Chua cai Git. Tai tai https://git-scm.com/download/win roi chay lai. & pause & exit /b 1)
git config --global --get user.name >nul || git config --global user.name "XThuy-TXT"
git config --global --get user.email >nul || git config --global user.email "XThuy-TXT@users.noreply.github.com"
git config core.autocrlf true
git add -A
git commit -m "Cap nhat tu may Windows" 2>nul
git pull --rebase origin main
git push -u origin main
echo.
echo Xong. Mo https://github.com/XThuy-TXT/FaceAttend-IoT/actions de xem GitHub build file APK (khoang 10 phut).
pause
