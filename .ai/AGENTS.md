# AGENTS.md: hướng dẫn cho người tiếp quản và trợ lý AI lập trình

> Đọc file này trước tiên. Mục tiêu: trong 15 phút chạy được dự án, chạy được test và biết việc tiếp theo.

## Dự án
**FaceAttend-IoT**: chấm công nhận diện khuôn mặt + quản lý nhân viên, đề tài môn Hệ thống nhúng.
ESP32-CAM / trạm Wokwi chụp ảnh → server Python (FastAPI) nhận diện bằng YuNet + SFace + Anti-Spoofing 2 lớp → ghi công vào SQLite → đồng bộ hai chiều lên 2 màn hình LCD 20×4 qua MQTT và đẩy telemetry lên ThingsBoard. Có 2 giao diện quản trị & kiosk (`ADMIN`): **Desktop** (Tkinter) và **Web** (`/web/`).

## Bản đồ thư mục
```
software/server/app/       # API (main.py), AI (face_engine.py, liveness.py), nghiệp vụ (attendance.py, hr.py, access.py), CSDL (db.py), IoT (iot.py), cầu mã máy (attcodec.py)
software/server/tests/     # pytest – dùng FakeEngine, KHÔNG cần ảnh người thật
software/desktop/          # faceattend_desktop/{app,camera,client,logic}.py + tests
software/web/              # HTML/JS thuần (/web/), không build; test bằng node --test
software/iot/              # ThingsBoard docker-compose, dashboard, mosquitto
firmware/station/          # Firmware & sơ đồ mạch Wokwi (ESP32 + 2 LCD 20×4 + RFID)
firmware/esp32cam/         # ESP32-CAM AI-Thinker sketch (PlatformIO / Arduino IDE)
firmware/reverse-engineering/  # module C att_codec, build.sh (biên dịch → objdump → tái tạo → test vi sai)
firmware/tests/            # Unit test sơ đồ chân & topic trạm Wokwi
hardware/                  # Bản sao 3 file Wokwi sẵn dùng + README BOM & sơ đồ chân
scripts/                   # wokwi_bridge.py, download_models.py, package_submission.py, win/*.bat
docs/                      # tài liệu thiết kế, kỹ nghệ ngược & design-system
third_party/               # Mã nguồn mở tham khảo (OpenCV Zoo, CameraWebServer)
.ai/                       # (thư mục này) bối cảnh, nhiệm vụ, quyết định, prompt
```

## Lệnh hay dùng
| Việc | Windows | Linux/macOS |
|---|---|---|
| Cài đặt | `scripts\win\setup.bat` | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python scripts/download_models.py` |
| Chạy server | `scripts\win\run_server.bat` | `.venv/bin/python -m uvicorn asgi:app --app-dir software/server --host 0.0.0.0 --port 8000` |
| Cầu nối Wokwi | `scripts\win\run_wokwi_bridge.bat` | `.venv/bin/python -u scripts/wokwi_bridge.py --topic faceattend-do81edp` |
| Dữ liệu mẫu | `scripts\win\seed_demo.bat` | `.venv/bin/python software/server/seed_demo.py` |
| Desktop | `scripts\win\run_desktop.bat` | `cd software/desktop && ../../.venv/bin/python -m faceattend_desktop.app --server http://127.0.0.1:8000` |
| **Toàn bộ test Python** | `scripts\win\run_tests.bat` | `.venv/bin/python -m pytest -q` (gốc dự án) |
| Test JS | `node --test "software/web/tests/*.test.js"` | như trên |
| Build + dịch ngược | (WSL/Git-Bash) `bash firmware/reverse-engineering/build.sh` | như trên |

## Quy tắc bắt buộc
1. **Mọi thay đổi logic phải kèm unit test**; `python -m pytest` phải xanh trước khi commit.
2. Logic nghiệp vụ chỉ nằm ở `software/server/`. Desktop/Web là client mỏng, chỉ gọi API.
3. Hàm thuần (không DOM, không Tk, không camera) tách ra `logic.py` / `utils.js` để test.
4. **Không commit ảnh khuôn mặt thật hay file `.db`**: đây là dữ liệu cá nhân (đã có `.gitignore`).
5. Sửa `att_codec.c` thì: chạy `build.sh` → copy sang `firmware/esp32cam/FaceAttendCam/` → cập nhật `attcodec_py.py` → test vi sai phải đạt.
6. Giao diện, tài liệu, thông báo lỗi viết **tiếng Việt**; tên biến/hàm viết tiếng Anh.
7. Quyết định kiến trúc mới thì thêm `decisions/ADR-xxx-*.md`; xong việc thì cập nhật `TASKS.md`.

## Việc tiếp theo
Xem `TASKS.md`, ưu tiên các mục **P1**.
