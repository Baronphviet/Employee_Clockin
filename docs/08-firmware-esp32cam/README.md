# 8. Thiết bị nhúng ESP32-CAM

## Phần cứng
| Linh kiện | Số lượng | Ghi chú |
|---|---|---|
| ESP32-CAM AI-Thinker (OV2640, 4MB PSRAM) | 1 | ~150 000đ |
| Mạch nạp ESP32-CAM-MB (USB) | 1 | hoặc USB-TTL FT232 |
| Cảm biến chuyển động HC-SR501 (PIR) | 1 | |
| Nút nhấn | 1 | |
| LED xanh, LED đỏ + điện trở 220 Ω | 2 | |
| Còi 5V + transistor S8050 + điện trở 1 kΩ | 1 | |
| Nguồn 5V 2A | 1 | ESP32-CAM sụt áp khi bật WiFi + camera nếu nguồn yếu |

## Sơ đồ chân
| ESP32-CAM | Nối tới |
|---|---|
| 5V, GND | Nguồn 5V |
| GPIO13 | PIR OUT |
| GPIO14 | Nút nhấn → GND (kéo lên nội) |
| GPIO15 | LED xanh → 220 Ω → GND |
| GPIO2 | LED đỏ → 220 Ω → GND |
| GPIO12 | 1 kΩ → bazơ S8050 (còi). **Lưu ý:** GPIO12 là chân strapping, phải ở mức thấp khi khởi động; mạch transistor bảo đảm điều này |
| GPIO4 | Đèn flash có sẵn trên bo |

> Các chân 2/12/13/14/15 trùng khe thẻ nhớ microSD, nên firmware **không** dùng thẻ nhớ.

## Phần mềm: `firmware/esp32cam/FaceAttendCam/`
| File | Nguồn |
|---|---|
| `FaceAttendCam.ino` | Viết mới, dựa trên `CameraWebServer.ino` (espressif/arduino-esp32, LGPL-2.1) |
| `camera_pins.h` | Giữ nguyên từ upstream |
| `att_codec.c/.h` | Module của nhóm (v1.1), dùng chung với server |

### Máy trạng thái
```mermaid
stateDiagram-v2
  [*] --> KhoiTao : bật nguồn
  KhoiTao --> Loi : esp_camera_init lỗi
  Loi --> [*] : ESP.restart()
  KhoiTao --> Cho : WiFi + NTP + web /status
  Cho --> Chup : PIR=1 hoặc nút=0 và đã qua 2,5 s
  Chup --> Gui : att_pack_header + HTTP POST
  Gui --> BaoKetQua : 200 (led green/yellow/red)
  Gui --> Gui : lỗi → thử lại ≤ 3 lần (flag retry)
  Gui --> BaoKetQua : hết lượt → LED đỏ
  BaoKetQua --> Cho
```
Watchdog 30 s: treo thì tự khởi động lại. Thiếu sáng (`aec_value > 1000`) thì bật flash và đặt cờ `0x02`.

## Nạp firmware
**Arduino IDE 2:** cài board *esp32 by Espressif* (≥ 3.0) → chọn *AI Thinker ESP32-CAM* → Partition *Huge APP* → mở `FaceAttendCam.ino`, sửa `WIFI_SSID`, `WIFI_PASS`, `SERVER_URL` (IP máy chạy server) → Upload.
**PlatformIO:** `cd firmware/esp32cam && pio run -t upload && pio device monitor`.

## Chưa có mạch: dùng mô phỏng
Có bo mạch ảo trên web và mạch Wokwi: xem [11. Mô phỏng phần cứng](../11-mo-phong-phan-cung/README.md). Ngoài ra còn bộ giả lập dòng lệnh:
```bat
python firmware\simulator\esp32_sim.py --webcam
python firmware\simulator\esp32_sim.py --image anh.jpg --corrupt
```
Bộ giả lập gửi **đúng** định dạng firmware (cùng thư viện att_codec), nên server không phân biệt được giả lập với mạch thật.

## Kiểm thử
| ID | Test | Kết quả |
|---|---|---|
| FW-U01..16 | `reverse-engineering/tests/test_att_codec.c`: CRC chuẩn, pack/unpack, lỗi CRC/magic/NULL/độ dài, phân loại 5 mốc giờ (chạy trên PC, cùng mã nguồn với firmware) | 16/16 đạt |
| FW-U17..19 | `firmware/tests/test_simulator.py`: gói tin giả lập hợp lệ, gói hỏng bị bắt, ký hiệu LED | Đạt |
| FW-M01 | Nạp mạch, mở Serial 115200 | In "FaceAttendCam sẵn sàng" + IP |
| FW-M02 | Vẫy tay trước PIR | Serial in JSON phản hồi; LED sáng tương ứng |
| FW-M03 | Tắt server rồi kích hoạt | 3 lần "HTTP lỗi", LED đỏ, không treo |
| FW-M04 | Mở `http://<ip-esp>/status` | JSON có `sent`, `failed`, `rssi` |

> Firmware **chưa được biên dịch** trong môi trường phát triển của nhóm (không có toolchain Xtensa). Cần biên dịch và nạp thử trên mạch thật (TASK-FW-01).
