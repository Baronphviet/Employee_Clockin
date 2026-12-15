# Phần 2 – App (di động) · 3. Tài liệu triển khai

App được **server phục vụ sẵn** tại `/m/`, không phải build gì thêm.

## Trên máy tính (thử nhanh)
Chạy `run_server.bat` rồi mở `http://127.0.0.1:8000/m/`. Bấm F12 → *Toggle device toolbar* để xem ở khung điện thoại. Đăng nhập mã `NV001`, mật khẩu `123456` (có sẵn khi chạy dữ liệu mẫu; app nhắc đổi mật khẩu).

## Trên điện thoại (cùng WiFi với máy chạy server)
1. Xem IP máy tính: `ipconfig` → IPv4, ví dụ `192.168.1.10`.
2. Server phải lắng nghe mọi địa chỉ (`run_server.bat` đã dùng `--host 0.0.0.0`). Cho phép Python qua Windows Firewall khi được hỏi.
3. Điện thoại mở `http://192.168.1.10:8000/m/` → menu trình duyệt → **Thêm vào màn hình chính**.

## Bật HTTPS để dùng camera trên điện thoại
Trình duyệt chặn camera trên HTTP thường. Hai cách:
- **Nhanh (khi demo):** dùng đường hầm HTTPS miễn phí, ví dụ `cloudflared tunnel --url http://localhost:8000`, rồi mở link `https://…trycloudflare.com/m/`.
- **Nội bộ:** tạo chứng chỉ bằng `mkcert` rồi chạy
  `python -m uvicorn asgi:app --host 0.0.0.0 --port 8443 --ssl-keyfile key.pem --ssl-certfile cert.pem`.

## Đóng gói thành app Android (.apk) – tuỳ chọn
Có thể bọc PWA bằng **Bubblewrap/TWA** (`npx @bubblewrap/cli init --manifest https://<domain>/m/manifest.json`) khi đã có domain HTTPS.

## App Android native (APK)
1. Push mã lên GitHub; workflow `.github/workflows/android-apk.yml` tự build.
2. Tải APK ở tab **Releases** (hoặc Actions → Artifacts `FaceAttend-APK`).
3. Cài trên điện thoại (cho phép nguồn không rõ), mở app, nhập IP máy chạy server (ví dụ `192.168.1.10`), mã nhân viên và mật khẩu.
4. Nếu điện thoại không kết nối được: kiểm tra cùng WiFi, Windows Firewall cho phép Python ở mạng Private, server chạy với `--host 0.0.0.0` (đã có trong `run_server.bat`).
