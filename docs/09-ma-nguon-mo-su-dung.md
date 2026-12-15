# 9. Mã nguồn mở đã dùng và phần phát triển thêm

Yêu cầu: *"vào GitHub tìm mã nguồn và đưa vào thực tế, phát triển thêm mã nguồn mở"*.

| Dự án GitHub | Phần dùng | Giấy phép | Lưu tại | Phát triển thêm |
|---|---|---|---|---|
| **espressif/arduino-esp32** – ví dụ CameraWebServer (commit d6b3940) | Cấu hình camera, `camera_pins.h`, quy tắc PSRAM, `/capture`, `/status` | LGPL-2.1 | `third_party/upstream_CameraWebServer/` | Kích hoạt bằng PIR/nút, NTP, gửi ảnh chủ động kèm header CRC, LED/còi, retry, watchdog, flash tự động, bỏ stream/control |
| **opencv/opencv_zoo** – YuNet (commit 48b10fa) | Model ONNX + wrapper `yunet.py` | MIT | `third_party/opencv_zoo/`, `server/models/` | Tự đặt kích thước đầu vào theo ảnh, chọn mặt lớn nhất, đánh giá chất lượng |
| **opencv/opencv_zoo** – SFace | Model ONNX + wrapper `sface.py` | Apache-2.0 | như trên | So khớp 1–N vector hoá, nhiều mẫu/người, ngưỡng cấu hình, lưu CSDL |
| **thingsboard/thingsboard** | IoT platform (chạy bằng Docker image) | Apache-2.0 | `iot/thingsboard/` | Định nghĩa telemetry, dashboard, rule chain cảnh báo |
| **eclipse/paho.mqtt.python** | Client MQTT | EPL-2.0 / EDL-1.0 | thư viện pip | Hàng đợi gửi bù, chế độ offline |
| **tiangolo/fastapi**, **encode/uvicorn** | Web framework | MIT / BSD | thư viện pip | Toàn bộ API nghiệp vụ |

## Đóng góp ngược cho cộng đồng (đề xuất)
- Gửi PR ví dụ "CameraWebServer → HTTP push client" cho arduino-esp32 (nhiều người hỏi cách gửi ảnh chủ động thay vì stream).
- Công bố `att_codec` (CRC-16 header cho ảnh IoT) dạng thư viện Arduino nhỏ, kèm test vi sai.
- Đăng toàn bộ dự án lên GitHub với giấy phép MIT (phần của nhóm), giữ nguyên giấy phép của phần upstream.
