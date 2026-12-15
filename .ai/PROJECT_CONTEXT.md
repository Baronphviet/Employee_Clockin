# Bối cảnh dự án

## Thuật ngữ
| Thuật ngữ | Nghĩa |
|---|---|
| Embedding / vector đặc trưng | 128 số thực do SFace sinh ra cho một khuôn mặt; hai mặt cùng người có cosine cao |
| Mẫu mặt (face sample) | Một embedding đã lưu cho một nhân viên; nên 3–5 mẫu/người |
| Ngưỡng (threshold) | Cosine tối thiểu để chấp nhận, mặc định 0,40 |
| Lượt IN/OUT | Lần quét đầu trong ngày = IN, các lần sau = OUT (giờ ra lấy lần cuối) |
| Cooldown | 60 s chống ghi trùng khi người đứng lâu trước camera |
| Grace | Số phút ân hạn sau giờ vào ca (mặc định 10) |
| att_codec | Module C: header gói tin 16 byte + CRC-16 + luật phân loại; dùng chung firmware/server |
| Gói tin / X-FA-Packet | Header 16 byte (dạng hex) gửi kèm ảnh |
| Vai trò | ADMIN (quản trị), MANAGER (trưởng phòng, chỉ phòng mình), EMPLOYEE (nhân viên) |
| Ca / đổi ca | Ca mặc định của từng người; `shift_overrides` đổi ca riêng một ngày |
| Khu vực (zone) | Một cửa gắn một trạm RFID (`device_id`), có luật PIN / khuôn mặt / trong ca |
| Trạm (station) | ESP32 + RC522 + OLED + keypad + relay; `firmware/station`, trạm ảo `web/sim/station.html` |
| NEED_PIN / NEED_FACE | Server yêu cầu thêm yếu tố xác thực trước khi mở cửa |
| FORCED | Cửa mở khi chưa có lượt xác thực hợp lệ trong 10 giây trước đó |

## Kiến trúc
Xem `docs/00-tong-quan/02-kien-truc.md`. Tóm tắt: ESP32-CAM → HTTP → FastAPI (AI + nghiệp vụ + SQLite) → MQTT → ThingsBoard; Web/App/Desktop đều gọi cùng REST API.

## Trạng thái hiện tại (v2.0, 13/12/2026)
- Bản 2 thêm quản lý nhân viên: `auth.py`, `hr.py`, `access.py`; mọi API quản trị cần `Authorization: Bearer` (xem ADR-007).
- 169 test Python + JS đều đạt (xem `docs/10-bao-cao-kiem-thu.md`); 23 test Dart chạy trên GitHub Actions.
- Trạm RFID `firmware/station` đã chạy trên Wokwi 13/12/2026: mở cửa, PIN, khuôn mặt, báo động cửa đều qua bridge tới server.
- Server, Web, App, Desktop chạy được trên Windows với Python 3.10+.
- Firmware viết xong nhưng **chưa biên dịch và nạp trên mạch thật**.
- ThingsBoard: đã test với broker MQTT thật (amqtt) nhưng chưa test với ThingsBoard thật.

## Phân công gợi ý cho nhóm
| Vai trò | Phần |
|---|---|
| Nhúng | firmware/, phần cứng, nạp mạch |
| AI | server/app/face_engine.py, đánh giá độ chính xác |
| Backend + IoT | server/, iot/ |
| Frontend | web/, mobile/, desktop/ |
| Kỹ nghệ ngược + tài liệu | reverse-engineering/, docs/ |
