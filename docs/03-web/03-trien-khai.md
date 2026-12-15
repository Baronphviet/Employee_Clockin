# Phần 3 – Web · 3. Tài liệu triển khai

## Chạy
Web nằm sẵn trong server: `run_server.bat` rồi mở `http://127.0.0.1:8000/`. Tài liệu API tương tác: `http://127.0.0.1:8000/docs`.

## Cấu hình server (biến môi trường, đặt trước khi chạy)
| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `FA_DB` | `server/data/faceattend.db` | File CSDL |
| `FA_SHIFT_START` / `FA_SHIFT_END` | `08:00` / `17:00` | Giờ vào / tan ca |
| `FA_GRACE` | `10` | Số phút ân hạn |
| `FA_THRESHOLD` | `0.40` | Ngưỡng cosine nhận diện |
| `FA_COOLDOWN` | `60` | Giây chống chấm trùng |
| `FA_DEVICE_KEY` | `esp32-demo-key` | API key của ESP32 |
| `FA_MQTT_HOST`, `FA_MQTT_PORT`, `FA_MQTT_TOKEN` | rỗng, 1883, rỗng | Kết nối ThingsBoard |

Ví dụ trên Windows: `set FA_SHIFT_START=08:30` rồi `run_server.bat`.

## Triển khai thật (gợi ý)
- Chạy sau reverse proxy **Caddy/Nginx** có HTTPS (bắt buộc nếu muốn webcam chạy trên máy khác hoặc điện thoại).
- Chạy nền như dịch vụ Windows bằng NSSM, hoặc Docker (xem `.ai/DEPLOY.md`).
- Sao lưu định kỳ file `faceattend.db`.
