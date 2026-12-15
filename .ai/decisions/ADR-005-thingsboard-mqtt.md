# ADR-005: ThingsBoard CE qua MQTT, server làm gateway, có chế độ offline
- **Bối cảnh:** Đề tài yêu cầu IoT platform mã nguồn mở. Gửi ảnh mặt lên platform là không cần thiết và rủi ro về dữ liệu cá nhân.
- **Quyết định:** Server publish *kết quả* (sự kiện chấm công, mặt lạ) lên `v1/devices/me/telemetry`. Có hàng đợi gửi bù. Khi chưa cấu hình thì chạy offline.
- **Hệ quả:** Dữ liệu sinh trắc học không rời server nội bộ; platform vẫn có dashboard và cảnh báo thời gian thực.
