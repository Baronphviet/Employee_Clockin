# Dashboard ThingsBoard gợi ý cho FaceAttend-IoT

Thiết bị (Device) tên `FaceAttend-Gateway`, profile mặc định, lấy **Access token** dán vào biến `FA_MQTT_TOKEN`.

Server FaceAttend publish lên topic `v1/devices/me/telemetry` các khoá:

| Khoá telemetry | Kiểu | Ý nghĩa |
|---|---|---|
| `event` | string | `attendance`, `unknown_face`, `employee_created` |
| `employee_code`, `employee_name` | string | Nhân viên vừa chấm công |
| `kind` | string | `IN` / `OUT` |
| `status` | string | `ON_TIME`, `LATE`, `EARLY_LEAVE`, `NORMAL_OUT` |
| `minutes_off` | int | Số phút muộn / về sớm |
| `score` | float | Điểm cosine của AI |
| `device_id` | string | ESP32-CAM nào gửi ảnh |

Widget nên tạo:
1. **Timeseries table** – các khoá trên, 50 dòng mới nhất (nhật ký ra vào thời gian thực).
2. **Card / Value**: `count(event == attendance)` trong ngày (dùng *Aggregation: COUNT*).
3. **Alarm table** – kết hợp Rule chain bên dưới.

## Rule chain cảnh báo
`Message Type Switch (Post telemetry)` → `Script filter`:
```js
return msg.event === 'unknown_face' || msg.status === 'LATE';
```
→ `Create alarm` (type `FaceAttendAlert`, severity `WARNING`) → (tuỳ chọn) `Send email` / `Telegram`.
