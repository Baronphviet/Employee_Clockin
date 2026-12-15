# 11. Mô phỏng phần cứng

Có hai mức mô phỏng, bổ sung cho nhau:

| | **A. Bo mạch ảo trên web** | **B. Mạch Wokwi** |
|---|---|---|
| Ở đâu | `http://127.0.0.1:8000/web/sim/` (`open_board_sim.bat`) | wokwi.com (trình duyệt) hoặc Wokwi for VS Code |
| Cần Internet | **Không** (chạy cùng server) | Có (Wokwi + MQTT broker công cộng) |
| Mô phỏng | Hành vi firmware (máy trạng thái, chống dội, gửi lại, cờ, LED/còi), sơ đồ mạch tương tác | **Chạy firmware C++ thật** trên CPU ESP32 ảo, GPIO, PIR, nút, LED, còi, WiFi |
| Camera | Webcam máy tính | Webcam máy tính (qua bridge) hoặc ảnh mẫu nhúng trong firmware |
| PIR | Bấm vào cảm biến, hoặc tự phát hiện chuyển động từ webcam | Bấm cảm biến → "Simulate Motion" |
| Dùng khi | Demo bảo vệ, không phụ thuộc mạng | Chứng minh firmware nhúng chạy được, trình bày sơ đồ nối dây |

---

## 11.1. Tài liệu mô tả
**Mục đích:** kiểm thử và trình diễn thiết bị chấm công khi chưa có (hoặc không mang theo) mạch ESP32-CAM thật.

| Mã | Chức năng | Bo ảo | Wokwi |
|---|---|---|---|
| SIM-01 | Cấp/ngắt nguồn, chuỗi khởi động in ra Serial (camera → WiFi → NTP → sẵn sàng) | ✔ | ✔ |
| SIM-02 | Kích hoạt bằng PIR (GPIO13) và nút nhấn (GPIO14), chống dội 2,5 s | ✔ | ✔ |
| SIM-03 | Đóng gói header att_codec 16 byte, hiện từng trường (magic, flags, CRC…) | ✔ (bảng soi gói tin) | ✔ (Serial) |
| SIM-04 | Gửi ảnh, nhận kết quả, LED xanh/đỏ/vàng + còi đúng như firmware | ✔ | ✔ |
| SIM-05 | Thiếu sáng → bật flash GPIO4 + cờ LOW_LIGHT | ✔ | (flash nháy khi chụp) |
| SIM-06 | Mất mạng → thử lại 3 lần với cờ RETRY; lỗi 4xx không gửi lại | ✔ | hết giờ chờ → LED đỏ |
| SIM-07 | Nhận diện khuôn mặt thật qua webcam máy tính | ✔ | ✔ (bridge) |
| SIM-08 | Không đưa ảnh khuôn mặt lên Internet | ✔ (offline) | ✔ (chỉ gửi tín hiệu kích hoạt + kết quả gồm led/trạng thái/mã NV) |

## 11.2. Tài liệu thiết kế

### A. Bo mạch ảo
```mermaid
flowchart LR
  UI[sim/index.html<br/>SVG mạch + Serial + soi gói tin] --> JS[sim.js]
  JS --> DEV[devicesim.js<br/>VirtualDevice = mô hình firmware]
  DEV --> CODEC[attcodec.js<br/>port của att_codec]
  JS -->|getUserMedia| CAM[Webcam = OV2640]
  JS -->|motionRatio| PIR[PIR ảo]
  DEV -->|POST /api/devices/esp32cam-sim/frame<br/>X-FA-Packet, X-Api-Key| S[Server]
```
- `VirtualDevice` **không đụng DOM**; mọi phần cứng (camera, mạng, LED, còi, đồng hồ, sleep) được tiêm vào. Nhờ vậy unit test được bằng Node với đồng hồ giả và mạng giả.
- `attcodec.js` cho kết quả **trùng từng byte** với mã máy `libattcodec` (test so với 3 vector sinh từ DLL/SO).
- PIR ảo: so 2 khung xám 32×24 liên tiếp; nếu hơn 8% điểm ảnh đổi quá 25 mức xám thì coi là có chuyển động.

### B. Wokwi
```mermaid
flowchart LR
  W[ESP32 ảo trên Wokwi<br/>sketch.ino + att_codec.c] -- MQTT --> BR[(broker.hivemq.com)]
  BR -- MQTT --> BRG[scripts/wokwi_bridge.py<br/>trên máy bạn]
  BRG -->|webcam| CAM[Webcam]
  BRG -->|HTTP| S[Server :8000]
  BRG -- "result {led,status,code}" --> BR --> W
```
- Vì sao cần bridge: Wokwi chỉ cho thiết bị ảo gọi tới máy cá nhân (localhost) qua *Private Gateway*, mà Private Gateway là tính năng trả phí. Gateway công cộng thì ra Internet được, nên dùng MQTT broker công cộng làm trung gian.
- Topic `faceattend/<TOPIC_ID>/{trigger,frame,result,status}`. **Đổi `TOPIC_ID` thành chuỗi riêng của nhóm** để không lẫn với người khác dùng chung broker.
- Công tắc gạt GPIO27: trái = webcam qua bridge (thiết bị chỉ gửi header với `payload_len = 0`; bridge chụp webcam rồi đóng gói lại header với độ dài thật và cờ `0x08 BRIDGE`), phải = gửi ảnh JPEG mẫu 1 920 byte nhúng trong firmware.
- Sơ đồ chân **giống hệt** FaceAttendCam.ino; có unit test tự kiểm tra điều này.

| Linh kiện Wokwi | id | Nối tới ESP32 |
|---|---|---|
| wokwi-pir-motion-sensor | pir1 | OUT→13, VCC→5V, GND |
| wokwi-pushbutton | btn1 | 1.r→14, 2.r→GND |
| wokwi-slide-switch | sw1 | 2→27, 1→GND, 3→3V3 |
| wokwi-led xanh/đỏ/trắng + 220 Ω | ledG/ledR/ledF | 15 / 2 / 4 |
| wokwi-buzzer | bz1 | 2→12, 1→GND |

## 11.3. Tài liệu triển khai

### A. Bo mạch ảo
1. `run_server.bat`
2. Mở `http://127.0.0.1:8000/web/sim/`, hoặc bấm *Bo mạch ảo (mô phỏng)* ở thanh bên của Web quản trị, hoặc chạy `open_board_sim.bat`.
3. Bấm **Cấp nguồn 5V** → cho phép dùng camera → bấm vào **PIR** hoặc **nút đỏ** (phím `b`), hoặc chỉ cần đi vào khung hình khi bật *PIR tự động*.
4. Muốn ra LED xanh: đăng ký khuôn mặt trước (Desktop hoặc Web → Nhân viên → Khuôn mặt).

### B. Wokwi (trình duyệt)
1. Vào https://wokwi.com → *New Project* → **ESP32**.
2. Mở `firmware/wokwi/`, chép nội dung vào các tab tương ứng: `sketch.ino`, `diagram.json`, `libraries.txt`; thêm tab mới (nút ▾ → *New file*) cho `att_codec.h`, `att_codec.c`, `sample_jpeg.h`.
3. Sửa `TOPIC_ID` thành chuỗi riêng, ví dụ `faceattend-nhom14-2026`.
4. Trên máy bạn: `run_server.bat`, rồi sửa `--topic` trong `run_wokwi_bridge.bat` cho giống bước 3 và chạy nó.
5. Wokwi bấm ▶. Bấm vào PIR → *Simulate Motion* hoặc bấm nút đỏ. Serial Monitor in header và kết quả; LED và còi phản hồi.

### B'. Wokwi trong VS Code (tuỳ chọn)
Cài extension *Wokwi Simulator*, biên dịch bằng Arduino CLI/PlatformIO, thêm `wokwi.toml` trỏ tới file `.bin`/`.elf` đã build, rồi *F1 → Wokwi: Start Simulator*.

## 11.4. Tài liệu kiểm thử

### Unit test tự động
| ID | File | Nội dung | Kết quả |
|---|---|---|---|
| SIM-U01..04 | `web/tests/attcodec.test.js` | CRC chuẩn; `packHeader` trùng byte với mã máy (3 vector); unpack + 4 mã lỗi; hex/describe | Đạt |
| SIM-U05..11 | `web/tests/devicesim.test.js` | Boot; nhận diện thành công (header hợp lệ, LED xanh, bíp 120 ms); chống dội 2,5 s; mất mạng → 3 lần, cờ RETRY, LED đỏ; 4xx không gửi lại; thiếu sáng → flash + LOW_LIGHT + LED vàng; motionRatio/meanBrightness | Đạt |
| SIM-U12 | `firmware/tests/test_wokwi.py::test_sketch_pins_match_real_firmware` | Chân sketch Wokwi = chân firmware thật | Đạt |
| SIM-U13 | `…::test_diagram_wiring_matches_sketch` | diagram.json nối đúng chân khai báo trong sketch, không dây treo | Đạt |
| SIM-U14 | `…::test_sample_jpeg_is_valid_and_fits_mqtt_buffer` | Ảnh mẫu là JPEG hợp lệ, vừa bộ đệm | Đạt |
| SIM-U15..18 | `…::test_trigger_*`, `test_frame_*`, `test_bad_packets_*`, `test_server_error_*` | Bridge đóng gói lại header đúng, không lộ họ tên, chuyển tiếp nguyên gói, xử lý gói hỏng / không có camera / lỗi server | Đạt |

### Kiểm thử tích hợp
- **Bo mạch ảo + server thật** (Playwright, camera giả của Chromium): cấp nguồn → bấm nút → Serial in `[200] {"led":"yellow","status":"no_face",…}`, bảng gói tin hiển thị đủ 7 trường, không có lỗi JS. Ảnh: `docs/images/sim_board.png`.
- **Bridge + broker MQTT thật (amqtt) + server thật**: một "thiết bị Wokwi giả" publish `frame` (ảnh mẫu) và `trigger`. Kết quả nhận về là `{"led":"yellow","status":"no_face"}` và `{"led":"red","status":"NO_CAMERA"}` (chạy với `--no-webcam`).

### Kiểm thử thủ công
| ID | Bước | Mong đợi |
|---|---|---|
| SIM-M01 | Bo ảo: cấp nguồn, đứng trước webcam (đã đăng ký mặt) | LED xanh sáng + bíp, kết quả "Tên – Vào: đúng giờ/đi muộn" |
| SIM-M02 | Bo ảo: tắt server rồi bấm nút | Serial "HTTP lỗi 0" ×3, LED đỏ |
| SIM-M03 | Bo ảo: đổi API key sai | Serial "HTTP lỗi 401" ×1 (không gửi lại), LED đỏ |
| SIM-M04 | Wokwi: chạy mô phỏng | Serial in "WiFi Wokwi-GUEST… OK", "MQTT broker.hivemq.com … OK" |
| SIM-M05 | Wokwi + bridge: Simulate Motion, công tắc trái | Bridge in "[trigger] … chụp webcam"; Wokwi nhận kết quả, LED tương ứng |
| SIM-M06 | Wokwi: công tắc phải, bấm nút | LED vàng (ảnh mẫu không có mặt) |
| SIM-M07 | Wokwi chạy, bridge tắt | Sau 8 s: "Hết thời gian chờ kết quả", LED đỏ |

> **Giới hạn:** sketch Wokwi và firmware thật **chưa được biên dịch** trong môi trường phát triển của nhóm. Lần chạy Wokwi đầu tiên chính là bước kiểm tra biên dịch (SIM-M04).
