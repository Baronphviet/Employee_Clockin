# Triển khai

## Demo trên 1 laptop Windows (buổi bảo vệ)
1. `setup.bat` (một lần, cần Internet để cài thư viện).
2. `run_server.bat`: tự tạo dữ liệu mẫu nếu CSDL trống, mở trình duyệt `http://127.0.0.1:8000`.
3. `run_desktop.bat`: đăng ký khuôn mặt từng thành viên, sau đó vào tab Kiosk.
4. (Có mạch) nạp firmware với `SERVER_URL=http://<IP laptop>:8000/...`; (không mạch) `run_simulator.bat`.
5. (Có Docker) `docker compose -f iot/thingsboard/docker-compose.yml up -d` rồi đặt `FA_MQTT_HOST`, `FA_MQTT_TOKEN`.

## Máy chủ Linux (thật)
```bash
git clone <repo> /opt/faceattend && cd /opt/faceattend
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
bash reverse-engineering/build.sh          # tạo libattcodec.so (mã máy)
sudo tee /etc/systemd/system/faceattend.service <<'UNIT'
[Unit]
Description=FaceAttend-IoT
After=network.target
[Service]
WorkingDirectory=/opt/faceattend/server
Environment=FA_MQTT_HOST=127.0.0.1
Environment=FA_MQTT_TOKEN=<token>
ExecStart=/opt/faceattend/.venv/bin/python -m uvicorn asgi:app --host 127.0.0.1 --port 8000
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl enable --now faceattend
```
Đặt Caddy phía trước để có HTTPS tự động: `faceattend.congty.vn { reverse_proxy 127.0.0.1:8000 }`.

## Sao lưu
Hằng đêm: `sqlite3 server/data/faceattend.db ".backup '/backup/fa-$(date +%F).db'"`.

## Danh sách kiểm tra trước khi chạy thật
- [ ] Đổi `FA_DEVICE_KEY` (không dùng `esp32-demo-key`)
- [ ] HTTPS bật
- [ ] Đã đo độ chính xác (TASK-AI-01) và chỉnh `FA_THRESHOLD`
- [ ] Có thông báo và đồng ý thu thập dữ liệu khuôn mặt của nhân viên (dữ liệu sinh trắc học là dữ liệu cá nhân nhạy cảm theo Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, hiệu lực từ 01/01/2026, và Nghị định 356/2025/NĐ-CP hướng dẫn thi hành)
