# Phần cứng & Sơ đồ đấu nối (Hardware — FaceAttend-IoT)

Thư mục này chứa thiết kế phần cứng & sơ đồ mô phỏng Wokwi chuẩn hoá cho hệ thống chấm công thông minh **FaceAttend-IoT**:

- [`wokwi/`](wokwi/): Bản sao đồng bộ của 3 file mạch trạm All-in-One (`diagram.json`, `libraries.txt`, `sketch.ino`) để nạp trực tiếp vào [wokwi.com](https://wokwi.com).

---

## 1. Bảng linh kiện (BOM — Bill of Materials)

| STT | Linh kiện | Mã / Chủng loại | Vai trò |
|---|---|---|---|
| 1 | Vi điều khiển trung tâm | **ESP32 DevKit v4** | Kết nối WiFi, MQTT, xử lý RFID, I2C, Keypad, Relay |
| 2 | Màn hình LCD #1 (`0x27`) | **LCD 20×4 I2C (Nền xanh dương)** | Hiển thị to, rõ kết quả chấm công (Khuôn mặt & RFID) |
| 3 | Màn hình LCD #2 (`0x26`) | **LCD 20×4 I2C (Nền xanh lá)** | Hiển thị trạng thái Trạm, WiFi/MQTT, bộ đếm OK/Từ chối, Cửa |
| 4 | Đầu đọc thẻ từ | **MFRC522 (RFID 13.56MHz)** | Đọc UID thẻ nhân viên (nguồn 3.3V) |
| 5 | Bàn phím ma trận | **Membrane Keypad 4×4** | Nhập PIN (phòng bảo mật), chuyển trạm `[A]`, kích Cam `[C]`, thẻ mẫu `[D]` |
| 6 | Cảm biến chuyển động | **PIR Motion Sensor (HC-SR501)** | Tự kích hoạt chụp ảnh nhận diện khi có người tới gần |
| 7 | Mô-đun đóng cắt | **Relay 5V 1 kênh** + LED xanh lá | Điều khiển mở chốt khoá cửa điện từ 5 giây |
| 8 | Công tắc cửa từ | **Slide Switch / Reed Switch** | Giám sát trạng thái đóng/mở cửa, cảnh báo cạy cửa trái phép |
| 9 | Cảnh báo âm thanh/ánh sáng | **Buzzer** + **LED Đỏ** + **LED Trắng** | Bíp xác nhận, báo động giả mạo/cửa cạy và đèn Flash Camera |

---

## 2. Bảng nối chân GPIO (ESP32 DevKit v4)

| Ngoại vi | Chân thiết bị | Chân ESP32 GPIO | Ghi chú |
|---|---|---|---|
| **LCD #1 (`0x27`) & LCD #2 (`0x26`)** | `SDA` / `SCL` | **GPIO 21 / GPIO 22** | Bus I2C chung, nguồn `5V` |
| **Đầu đọc thẻ MFRC522** | `SDA (SS)` / `RST` | **GPIO 5 / GPIO 4** | Chỉ cấp nguồn `3.3V` |
| **Bus SPI (MFRC522)** | `SCK / MISO / MOSI` | **GPIO 18 / 19 / 23** | SPI phần cứng |
| **Keypad 4×4 (Hàng R1–R4)** | `R1 / R2 / R3 / R4` | **GPIO 13 / 14 / 27 / 26** | Quét ma trận phím |
| **Keypad 4×4 (Cột C1–C4)** | `C1 / C2 / C3 / C4` | **GPIO 25 / 33 / 32 / 15** | Quét ma trận phím |
| **Cảm biến PIR** | `OUT` | **GPIO 35** | Chân Input-only |
| **Công tắc cửa** | `PIN` | **GPIO 34** | Chân Input-only |
| **Relay khoá cửa** | `IN` | **GPIO 16** | Kích mức HIGH mở cửa |
| **Còi (Buzzer)** | `+` | **GPIO 17** | Phát âm báo (`tone`) |
| **LED Báo động** | `Anode (+)` | **GPIO 2** | Qua trở 220Ω |
| **LED CAM FLASH** | `Anode (+)` | **GPIO 12** | Qua trở 220Ω |
