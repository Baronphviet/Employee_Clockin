# 0.1. Giới thiệu đề tài

**Tên đề tài:** Hệ thống chấm công tích hợp nhận diện khuôn mặt và quản lý nhân viên (FaceAttend-IoT)
**Môn học:** Hệ thống nhúng

## Bài toán
Chấm công bằng thẻ hoặc vân tay dễ bị chấm hộ, phải chạm tay chung và tốn công tổng hợp. Hệ thống này dùng thiết bị nhúng **ESP32-CAM** đặt ở cửa: có người đến thì chụp ảnh và gửi về server. Server dùng **AI nhận diện khuôn mặt** để xác định nhân viên, ghi giờ vào/ra, phân loại đúng giờ/đi muộn/về sớm, rồi đẩy sự kiện lên **IoT platform ThingsBoard** để giám sát thời gian thực.

## Phạm vi: 4 phần theo yêu cầu của thầy
| Phần | Thư mục | Người dùng | Vai trò |
|---|---|---|---|
| 1. **Desktop** | `desktop/` | Bảo vệ, lễ tân, admin | Kiosk chấm công bằng webcam, quản lý nhân viên, đăng ký khuôn mặt, xem/xuất bảng công |
| 2. **App** | `mobile_flutter/` (Android native, APK) + `mobile/` (PWA) | Nhân viên | App điện thoại: xem công, lịch sử, tự chấm công bằng camera trước, chống chấm hộ |
| 3. **Web** | `web/` | Quản lý, nhân sự | Dashboard quản trị: tổng quan, CRUD nhân viên, bảng công, báo cáo tháng, thiết bị và IoT |
| 4. **AI** | `server/app/face_engine.py` + `.ai/` | Hệ thống + người phát triển sau | (a) AI nhận diện khuôn mặt YuNet + SFace; (b) **Project AI** để quản lý, phát triển, triển khai: ngữ cảnh, quy ước, nhiệm vụ, quyết định kiến trúc, để người sau (hoặc trợ lý AI) đọc là làm tiếp được |

Kèm theo:
- **Thiết bị nhúng** `firmware/`: ESP32-CAM, PIR, nút, LED, còi; có bộ giả lập.
- **Server lõi** `server/`: FastAPI + SQLite, phục vụ cả 4 phần.
- **Kỹ nghệ ngược** `reverse-engineering/` + `docs/05-*`.
- **Dựng ngược yêu cầu từ mã nguồn mở** `docs/06-*`.
- **IoT platform mã nguồn mở** `iot/` + `docs/07-*`.

## Cấu trúc mỗi phần tài liệu
Mỗi phần có 4 tài liệu: **mô tả** (yêu cầu, use case), **thiết kế** (kiến trúc, lớp, giao diện, luồng), **triển khai** (cài đặt, chạy, cấu hình) và **kiểm thử** (kế hoạch, ca kiểm thử, unit test, kết quả).
