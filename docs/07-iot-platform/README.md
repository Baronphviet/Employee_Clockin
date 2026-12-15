# 7. IoT platform mã nguồn mở: ThingsBoard

## Vì sao chọn ThingsBoard Community Edition
| Tiêu chí | ThingsBoard CE | Node-RED | Home Assistant |
|---|---|---|---|
| Giấy phép | Apache-2.0 | Apache-2.0 | Apache-2.0 |
| Quản lý nhiều thiết bị, token riêng | Có | Không có sẵn | Hướng tới nhà ở |
| Dashboard kéo thả | Có | Cần thêm node dashboard | Có |
| Rule engine, cảnh báo | Có (rule chain) | Có (flow) | Có (automation) |
| Giao thức | MQTT, HTTP, CoAP, LwM2M | Mọi thứ qua node | Nhiều |
| Phù hợp doanh nghiệp/chấm công | **Tốt nhất** | Trung bình | Kém |

Mã nguồn: github.com/thingsboard/thingsboard.

## Kiến trúc tích hợp
```mermaid
flowchart LR
  S[Server FaceAttend<br/>IoTPublisher] -- "MQTT 1883<br/>user = access token<br/>topic v1/devices/me/telemetry" --> TB[ThingsBoard]
  TB --> DB[(Telemetry DB)]
  TB --> RC[Rule chain:<br/>unknown_face hoặc LATE → Alarm]
  RC --> N[Email / Telegram]
  TB --> D[Dashboard thời gian thực]
```
Server đóng vai **gateway**: ESP32 gửi ảnh cho server (vì phải chạy AI ở đó), còn server đẩy *kết quả đã xử lý* lên ThingsBoard. Nhờ vậy platform không phải nhận ảnh, và dữ liệu khuôn mặt không rời khỏi server nội bộ.

## Thiết kế `IoTPublisher` (`server/app/iot.py`)
- **Ba chế độ:** `offline` (chưa cấu hình, chỉ lưu bộ đệm để Web hiển thị), `disconnected` và `connected`.
- **Không mất dữ liệu:** mọi sự kiện vào hàng đợi `pending` (tối đa 1 000). Khi `on_connect` được gọi thì `flush()` gửi bù toàn bộ, QoS 1.
- **Định dạng ThingsBoard:** `{"ts": <ms>, "values": {...}}`, chỉ giữ giá trị kiểu đơn (số, chuỗi, bool).
- **Tiêm phụ thuộc** `client_factory`: test đưa vào client MQTT giả, không cần broker.

## Triển khai
1. Cài Docker Desktop → `cd iot/thingsboard` → `docker compose run --rm -e INSTALL_TB=true -e LOAD_DEMO=true thingsboard-ce` (lần đầu) → `docker compose up -d` → mở `http://localhost:8080`, đăng nhập `tenant@thingsboard.org` / `tenant`.
2. *Devices → +* tạo `FaceAttend-Gateway` → copy **Access token**.
3. Chạy server với:
   ```bat
   set FA_MQTT_HOST=127.0.0.1
   set FA_MQTT_TOKEN=<access token>
   run_server.bat
   ```
4. Web → *Thiết bị & IoT* sẽ hiện `connected`. Tạo dashboard theo `iot/thingsboard/dashboard_widgets.md`.

Không có Docker: dùng **demo.thingsboard.io** (tạo tài khoản miễn phí, `FA_MQTT_HOST=demo.thingsboard.io`), hoặc broker **Eclipse Mosquitto** (`iot/mosquitto.conf`) để quan sát bằng `mosquitto_sub -t "#" -v`.

## Kiểm thử
| ID | Test | Kết quả |
|---|---|---|
| IOT-U01 | `test_offline_mode_buffers_events` | Đạt |
| IOT-U02 | `test_publish_after_connect_flushes_pending`: chưa kết nối thì giữ lại, kết nối thì gửi bù, đúng topic, đúng token | Đạt |
| IOT-U03 | `test_to_telemetry_drops_nested` | Đạt |
| IOT-I01 | `test_iot_mqtt_e2e`: broker MQTT thật (amqtt) + subscriber paho nhận đúng JSON | Đạt |
