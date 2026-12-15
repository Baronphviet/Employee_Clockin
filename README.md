# FaceAttend-IoT: Hệ thống chấm công tích hợp nhận diện khuôn mặt và quản lý nhân viên

Đề tài môn **Hệ thống nhúng**. ESP32-CAM chụp ảnh tại cửa → server AI (YuNet + SFace) nhận diện → ghi công → đẩy lên IoT platform **ThingsBoard**. Có 4 phần **Desktop · App · Web · AI**.

**Bản 2** thêm **quản lý nhân viên**: đăng nhập + phân quyền (quản trị / trưởng phòng / nhân viên), ca làm việc, nghỉ phép có duyệt, bảng lương, và **trạm phần cứng** ESP32 + đầu đọc thẻ RFID RC522 + màn OLED + bàn phím PIN + relay khoá cửa (mô phỏng trên Wokwi và trạm ảo trên web). Xem [`docs/12-quan-ly-nhan-vien/`](docs/12-quan-ly-nhan-vien/01-mo-ta.md).

![Web quản trị](docs/images/web_dash.png)

## Chạy nhanh trên Windows
1. Cài **Python 3.9+** (python.org, tích *Add to PATH* và *tcl/tk*). Node.js là tuỳ chọn, chỉ cần cho test JS.
2. Bấm đúp **`setup.bat`** (một lần).
3. Bấm đúp **`run_server.bat`**: trình duyệt tự mở trang Web quản trị (có sẵn 5 nhân viên mẫu). Đăng nhập **`admin` / `admin123`**.
4. Bấm đúp **`run_desktop.bat`**: đăng nhập admin → chọn nhân viên → *Đăng ký khuôn mặt* 3 lần → tab *Kiosk* → bật camera.
5. App nhân viên: mở `http://127.0.0.1:8000/m/`, đăng nhập `NV001` / `123456`.
6. Chưa có mạch ESP32 thì có 3 cách mô phỏng:
   - **Bo mạch ảo** (offline): mở `http://127.0.0.1:8000/web/sim/` hoặc chạy `open_board_sim.bat`
   - **Trạm RFID ảo** (offline): `open_station_sim.bat`. Bấm thẻ, nhập PIN `1234`, gạt cửa
   - **Mạch Wokwi**: camera `firmware/wokwi/`, trạm RFID `firmware/station/` + `run_wokwi_bridge.bat`
   - Giả lập dòng lệnh: `run_simulator.bat`
   Xem `docs/11-mo-phong-phan-cung/`.
7. Kiểm thử: **`run_tests.bat`**.

## Đáp ứng yêu cầu của đề tài
| # | Yêu cầu | Ở đâu |
|---|---|---|
| 1 | Đủ 4 phần (Desktop, App, Web, AI), mỗi phần có tài liệu mô tả, thiết kế, triển khai, kiểm thử + unit test | `docs/01-desktop` · `02-app` · `03-web` · `04-ai`; test trong `*/tests` |
| 2 | Project AI để quản lý, phát triển, triển khai | `.ai/` (AGENTS, TASKS, ROADMAP, ADR, prompts, DEPLOY, HANDOVER), `AGENTS.md`, `CLAUDE.md` |
| 3 | Lấy mã nguồn GitHub đưa vào thực tế và phát triển thêm | `third_party/`, `docs/09-ma-nguon-mo-su-dung.md` |
| 4 | Kỹ nghệ ngược: viết module, từ mã máy dịch ngược rồi quay lại phân tích | `reverse-engineering/`, `docs/05-ky-nghe-nguoc/` |
| 5 | Từ mã nguồn mở dựng ngược yêu cầu chức năng | `docs/06-dung-nguoc-yeu-cau/` |
| + | Mô phỏng phần cứng (bo mạch ảo offline + Wokwi) | `web/sim/`, `firmware/wokwi/`, `docs/11-mo-phong-phan-cung/` |
| + | Quản lý nhân viên + trạm phần cứng RFID/OLED/khoá cửa | `server/app/{auth,hr,access}.py`, `firmware/station/`, `web/sim/station.html`, `docs/12-quan-ly-nhan-vien/` |
| 6 | IoT platform mã nguồn mở | `iot/`, `server/app/iot.py`, `docs/07-iot-platform/` |

## Cấu trúc
```
server/   FastAPI + SQLite + AI + IoT     web/      Web quản trị (/web)
desktop/  App Desktop Tkinter             mobile/   App nhân viên PWA (/m)
firmware/ ESP32-CAM, trạm RFID, giả lập    iot/      ThingsBoard, Mosquitto
mobile_flutter/  App Android native (APK build bằng GitHub Actions)
reverse-engineering/  module C att_codec, dịch ngược, tái tạo, test vi sai
docs/     tài liệu đầy đủ                  .ai/      project AI
third_party/  mã nguồn mở gốc (CameraWebServer, opencv_zoo)
```
Mục lục tài liệu: [`docs/README.md`](docs/README.md) · Báo cáo kiểm thử: [`docs/10-bao-cao-kiem-thu.md`](docs/10-bao-cao-kiem-thu.md)

## Giấy phép
Phần do nhóm viết: MIT. Mã nguồn bên thứ ba giữ giấy phép gốc (LGPL-2.1, MIT, Apache-2.0); xem `third_party/`.
