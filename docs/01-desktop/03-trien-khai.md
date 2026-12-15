# Phần 1 – Desktop · 3. Tài liệu triển khai

## Yêu cầu
Windows 10/11, Python 3.9+ (khi cài nhớ tích *tcl/tk* và *Add to PATH*), webcam. Server FaceAttend phải đang chạy (mặc định `http://127.0.0.1:8000`).

## Cài đặt và chạy
```bat
:: một lần, tại thư mục gốc dự án
setup.bat
:: mở server (cửa sổ 1)
run_server.bat
:: mở desktop (cửa sổ 2)
run_desktop.bat
```
Chạy tay:
```bat
.venv\Scripts\activate
cd desktop
python -m faceattend_desktop.app --server http://127.0.0.1:8000 --camera 0
```
Tham số: `--server` (máy chủ ở máy khác trong LAN, ví dụ `http://192.168.1.10:8000`), `--camera` (chỉ số webcam: 0 là webcam tích hợp, 1 là webcam USB).

## Đóng gói thành file .exe (tuỳ chọn)
```bat
pip install pyinstaller
cd desktop
pyinstaller --noconsole --onefile -n FaceAttendDesktop faceattend_desktop\app.py
```

## Sự cố thường gặp
| Hiện tượng | Cách xử lý |
|---|---|
| "Không mở được webcam" | Windows → Settings → Privacy → Camera → cho phép ứng dụng desktop; thử `--camera 1` |
| Thanh trạng thái "Mất kết nối server" | Chạy `run_server.bat`; kiểm tra tường lửa nếu server ở máy khác |
| `No module named tkinter` | Cài lại Python, tích *tcl/tk and IDLE* |
