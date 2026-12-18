# FaceAttend-IoT — Hệ thống Chấm công Khuôn mặt AI, Anti-Spoofing & Kiểm soát Ra vào IoT

Đề tài môn **Hệ thống nhúng**. Hệ thống kết hợp **nhận diện khuôn mặt (YuNet + SFace)** tích hợp **chống giả mạo 2 lớp (Passive + Active Liveness)**, **quản lý đa ca / ca đêm & chấm công thông minh**, **kiểm soát cửa RFID / PIN / Camera**, **cầu nối MQTT hai chiều với trạm Wokwi (2 màn hình LCD 20×4)** và giám sát **IoT ThingsBoard**.

---

## Kiến trúc tổng quan

```text
┌───────────────────────────┐      HTTP/JSON       ┌────────────────────────────────────────┐
│  Client Kiosk & Quản trị  │ ◄──────────────────► │        FastAPI Server (port 8000)      │
│  • Web (/web/ Sáng/Tối)   │                      │  • AI: YuNet + SFace (ONNX)            │
│  • Desktop (Tkinter)      │                      │  • Anti-Spoofing 2 lớp + SpoofGuard    │
└───────────────────────────┘                      │  • Nghiệp vụ đa ca / ca đêm / Lương    │
                                                   │  • Access Control (RFID / PIN / Face)  │
┌───────────────────────────┐   MQTT 2 chiều       │  • SQLite Database & att_codec (C/Py)  │
│  Trạm Wokwi / ESP32-CAM   │ ◄──────────────────► └───────────────────┬────────────────────┘
│  • Dual LCD 20×4 (I2C)    │   (wokwi_bridge.py)                      │ MQTT Telemetry
│  • MFRC522 RFID + Keypad  │                                          ▼
│  • PIR, Relay cửa, Còi    │                      ┌────────────────────────────────────────┐
└───────────────────────────┘                      │      ThingsBoard / Mosquitto IoT       │
                                                   └────────────────────────────────────────┘
```

---

## Tính năng cốt lõi

- **Quản trị tập trung (`ADMIN`)**: Quản lý hồ sơ nhân viên, đăng ký khuôn mặt, cấp/khoá tài khoản quản trị, phân ca làm việc, duyệt đơn nghỉ phép, tính bảng công/lương và cấu hình khu vực kiểm soát cửa.
- **Nhận diện khuôn mặt & Anti-Spoofing 2 lớp**:
  - **Lớp thụ động (Passive)**: Kiểm tra độ nét biên Laplacian, phổ tần số cao, viền bezel màn hình/ảnh in và độ tương phản cục bộ.
  - **Lớp chủ động (Active 2 bước)**: Yêu cầu giữ mặt thẳng trong khung định vị oval rồi quay nhẹ đầu trái/phải (`verify_active_challenge`), chặn dịch chuyển phẳng (`planar_shift`) và tự động tạm khoá thiết bị 5 giây nếu phát hiện nghi vấn giả mạo liên tiếp (`SpoofGuard`).
- **Nghiệp vụ chấm công đa ca & ca đêm**:
  - Hỗ trợ **Ca đêm** xuyên ngày (ví dụ `22:00 – 06:00`) và gán **nhiều ca** cho cùng một nhân viên (ràng buộc tối thiểu **cách nhau ≥ 3 tiếng**).
  - Cho phép chấm `IN` từ **trước giờ vào ca 30 phút** đến hết ca (`ON_TIME` trong thời gian ân hạn, `LATE` ghi rõ số phút đi muộn).
  - Tự động bỏ qua lượt quét trùng trong **20 phút đầu** sau khi chấm `IN`; chỉ ghi nhận **1 lần chấm `OUT` sau khi hết giờ ca**; hết ca không chấm công và không có đơn nghỉ sẽ tự động ghi nhận **Vắng không phép (`ABSENT`)**.
  - Chu kỳ quét Kiosk Web & Desktop: **delay 3 giây**.
- **Đồng bộ 2 chiều với trạm Wokwi (Dual LCD 20×4)**:
  - Mạch Wokwi tại [`firmware/station/`](firmware/station/) (và bản sao tại [`hardware/wokwi/`](hardware/wokwi/)) trang bị **2 màn hình LCD 20×4 I2C**:
    - **LCD #1 (`0x27`, nền xanh dương)**: Hiển thị kết quả chấm công (Khuôn mặt & RFID), lý do từ chối hoặc cảnh báo giả mạo.
    - **LCD #2 (`0x26`, nền xanh lá)**: Hiển thị trạng thái trạm, WiFi/MQTT, bộ đếm `OK` / `Từ chối` và trạng thái đóng/mở cửa.
  - Cả **Chấm khuôn mặt (Web/Desktop)** lẫn **Quẹt thẻ RFID / Nhập PIN (Wokwi)** đều đồng bộ trạng thái tức thì lên 2 màn hình LCD qua [`scripts/wokwi_bridge.py`](scripts/wokwi_bridge.py).
- **Kỹ nghệ ngược & Giao thức nhị phân (`att_codec`)**:
  - Module C tối ưu gói tin nhúng tại [`firmware/reverse-engineering/`](firmware/reverse-engineering/), kèm quy trình biên dịch, dịch ngược ASM, tái tạo Python/JS và kiểm thử vi sai (differential testing).

---

## Cấu trúc thư mục

```text
FaceAttend/
├── software/
│   ├── server/               # FastAPI + SQLite + AI (YuNet/SFace) + Anti-Spoofing + HR/Access
│   ├── web/                  # Giao diện Web Admin & Web Kiosk (Sáng / Tối) phục vụ tại /web/
│   ├── desktop/              # Ứng dụng Desktop Python Tkinter (Kiosk + Quản trị)
│   └── iot/                  # Cấu hình Mosquitto & ThingsBoard Docker/Dashboard
├── firmware/
│   ├── station/              # Firmware & sơ đồ mạch All-in-One Wokwi (ESP32 + Dual LCD 20x4 + RFID)
│   ├── esp32cam/             # Firmware PlatformIO cho bo mạch AI-Thinker ESP32-CAM thực tế
│   ├── reverse-engineering/  # Module C att_codec, mã dịch ngược ASM, tái tạo & test vi sai
│   └── tests/                # Unit test kiểm tra sơ đồ chân & topic firmware
├── hardware/
│   ├── wokwi/                # Bản sao sẵn dùng của 3 file Wokwi (diagram.json, libraries.txt, sketch.ino)
│   └── README.md             # Bảng linh kiện (BOM) & sơ đồ nối chân GPIO thực tế
├── scripts/
│   ├── wokwi_bridge.py       # Cầu nối MQTT <-> HTTP server hai chiều
│   ├── download_models.py    # Tải model ONNX (YuNet + SFace) vào software/server/models/
│   ├── package_submission.py # Đóng gói thư mục nộp bài
│   └── win/                  # Bộ script .bat chạy nhanh trên Windows
├── docs/                     # Tài liệu thiết kế, đặc tả, kỹ nghệ ngược & design-system
├── third_party/              # Mã nguồn mở tham khảo (OpenCV Zoo, CameraWebServer)
├── HUONG_DAN_SU_DUNG.md      # Hướng dẫn cài đặt, nạp Wokwi & 5 kịch bản demo chi tiết
├── pytest.ini                # Cấu hình test Python toàn dự án
└── requirements.txt          # Danh sách thư viện Python
```

---

## Yêu cầu môi trường & Cài đặt

### Yêu cầu
- **Python 3.10+** (khuyến nghị 3.11–3.13; trên Linux cần `python3-venv` và `python3-tk` nếu chạy Desktop App).
- **Node.js 18+** (tùy chọn, dùng để chạy unit test JavaScript).
- **GCC / binutils** (tùy chọn, nếu muốn biên dịch lại thư viện C `att_codec` trên Linux).

### Khởi chạy nhanh (Linux / macOS)

Thực hiện tại thư mục gốc dự án (`FaceAttend/`):

```bash
# 1. Tạo môi trường ảo, cài thư viện và tải model AI (chỉ cần làm lần đầu)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/download_models.py

# (Tùy chọn) Tạo dữ liệu nhân viên & ca làm việc mẫu
.venv/bin/python software/server/seed_demo.py

# 2. Terminal 1 — Khởi chạy FastAPI Server
.venv/bin/python -m uvicorn asgi:app --app-dir software/server --host 0.0.0.0 --port 8000

# 3. Terminal 2 — Khởi chạy Cầu nối Wokwi hai chiều (thêm --no-webcam nếu không gắn camera)
.venv/bin/python -u scripts/wokwi_bridge.py --topic faceattend-do81edp
```

- **Web Quản trị & Chấm công Kiosk**: [http://127.0.0.1:8000/web/](http://127.0.0.1:8000/web/) *(Tài khoản mặc định: `admin` / `admin123`)*.
- **Desktop App**:
  ```bash
  cd software/desktop && ../../.venv/bin/python -m faceattend_desktop.app --server http://127.0.0.1:8000
  ```

### Khởi chạy trên Windows
Sử dụng bộ script có sẵn trong [`scripts/win/`](scripts/win/):
1. Chạy **`setup.bat`** lần đầu để tạo `.venv`, cài thư viện và tải model AI.
2. (Tùy chọn) Chạy **`seed_demo.bat`** để nạp dữ liệu mẫu.
3. Chạy **`run_server.bat`**, **`run_wokwi_bridge.bat`** và/hoặc **`run_desktop.bat`**.

---

## Mô phỏng Wokwi (Dual LCD 20×4)

1. Mở [wokwi.com](https://wokwi.com) → tạo dự án **ESP32**.
2. Nạp 3 file từ [`firmware/station/`](firmware/station/) (hoặc [`hardware/wokwi/`](hardware/wokwi/)): `libraries.txt`, `diagram.json`, `sketch.ino`.
3. Kiểm tra `TOPIC_ID` đầu file `sketch.ino` (mặc định `"faceattend-do81edp"`) khớp với cờ `--topic` của `wokwi_bridge.py`.
4. Bấm **Start Simulation** và thao tác thử:

| Phím / Linh kiện | Thao tác | Tác dụng |
|---|---|---|
| **Phím `D`** | Bấm trên Keypad 4×4 | Quẹt luân phiên 3 thẻ RFID mẫu (`01:02:03:04` → `11:22:33:44` → `AA:BB:CC:DD`) |
| **Đầu đọc MFRC522** | Click chọn/nhập UID | Quẹt thẻ RFID với UID tùy ý |
| **Phím `A`** | Bấm trên Keypad 4×4 | Chuyển trạm `station-01` (Cửa chính) ↔ `station-02` (Phòng server PIN + Face) |
| **Phím `0–9`, `*`, `#`** | Bấm trên Keypad 4×4 | Nhập mã PIN (`*` xóa, `#` gửi) |
| **Phím `C` / Cảm biến `PIR`** | Bấm `C` hoặc *Simulate motion* | Kích hoạt đèn Flash & chụp ảnh webcam chấm công qua AI |
| **Công tắc `door1`** | Gạt mở khi Relay đang đóng | Mô phỏng cạy cửa trái phép (hú còi, nháy LED đỏ, ghi log `FORCED`) |

Chi tiết sơ đồ chân GPIO và 5 kịch bản demo xem tại **[`hardware/README.md`](hardware/README.md)** và **[`HUONG_DAN_SU_DUNG.md`](HUONG_DAN_SU_DUNG.md)**.

---

## Kiểm thử tự động

```bash
# Toàn bộ test Python (Server, Desktop, Firmware, Kỹ nghệ ngược)
.venv/bin/python -m pytest -q

# Toàn bộ test JavaScript (Web utils, attcodec, Liveness Guide)
node --test "software/web/tests/*.test.js"

# (Tùy chọn, Linux) Biên dịch C att_codec, dịch ngược ASM & chạy kiểm thử vi sai
bash firmware/reverse-engineering/build.sh
```

Trên Windows, có thể chạy nhanh toàn bộ kiểm thử bằng `scripts\win\run_tests.bat`.

---

## Tài liệu chi tiết
- Hướng dẫn cài đặt, nạp mạch Wokwi & kịch bản demo: [`HUONG_DAN_SU_DUNG.md`](HUONG_DAN_SU_DUNG.md)
- Bảng linh kiện (BOM) & sơ đồ chân GPIO: [`hardware/README.md`](hardware/README.md)
- Mục lục tài liệu kỹ thuật & báo cáo: [`docs/README.md`](docs/README.md)
