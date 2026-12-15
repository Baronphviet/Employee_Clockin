# ADR-001: Nhận diện khuôn mặt chạy trên server, ESP32-CAM chỉ chụp và gửi
- **Trạng thái:** Chấp nhận · **Ngày:** 2026-12
- **Bối cảnh:** ESP32 có 520 KB SRAM + 4 MB PSRAM. Thư viện `esp-who` có nhận diện trên chip nhưng độ chính xác thấp, chỉ lưu vài chục người, cập nhật model khó. Model SFace nặng 37 MB.
- **Quyết định:** ESP32-CAM chụp JPEG VGA và gửi HTTP; server làm phát hiện, nhận diện và ghi công.
- **Hệ quả:** (+) chính xác cao, dễ nâng cấp model, quản lý tập trung. (−) cần mạng WiFi ổn định, nên firmware có retry và LED báo lỗi. Có thể xem lại khi dùng ESP32-S3 + model nhẹ.
