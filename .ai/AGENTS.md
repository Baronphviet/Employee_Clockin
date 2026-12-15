# AGENTS.md: hướng dẫn cho người tiếp quản và trợ lý AI lập trình

> Đọc file này trước tiên. Mục tiêu: trong 15 phút chạy được dự án, chạy được test và biết việc tiếp theo.

## Dự án
**FaceAttend-IoT**: chấm công nhận diện khuôn mặt + quản lý nhân viên, đề tài môn Hệ thống nhúng.
ESP32-CAM chụp ảnh → server Python (FastAPI) nhận diện bằng YuNet + SFace → ghi công vào SQLite → đẩy telemetry lên ThingsBoard qua MQTT. Có 3 giao diện: **Desktop** (Tkinter), **App** (PWA `/m`), **Web** (`/web`).

## Bản đồ thư mục
```
server/app/        # API (main.py), AI (face_engine.py), nghiệp vụ (attendance.py), CSDL (db.py), IoT (iot.py), cầu mã máy (attcodec.py)
server/tests/      # pytest – dùng FakeEngine, KHÔNG cần ảnh người thật
desktop/           # faceattend_desktop/{app,camera,client,logic}.py + tests
web/  mobile/      # HTML/JS thuần, không build; test bằng node --test
firmware/          # ESP32-CAM sketch, mạch Wokwi (firmware/wokwi), bộ giả lập Python
web/sim/           # bo mạch ảo (mô phỏng phần cứng offline)
reverse-engineering/  # module C att_codec, build.sh (biên dịch → objdump → tái tạo → test vi sai)
iot/               # ThingsBoard docker-compose, dashboard, mosquitto
docs/              # tài liệu 4 phần + kỹ nghệ ngược + dựng ngược yêu cầu
.ai/               # (thư mục này) bối cảnh, nhiệm vụ, quyết định, prompt
```

## Lệnh hay dùng
| Việc | Windows | Linux/macOS |
|---|---|---|
| Cài đặt | `setup.bat` | `python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt` |
| Chạy server | `run_server.bat` | `cd server && python -m uvicorn asgi:app --host 0.0.0.0 --port 8000` |
| Dữ liệu mẫu | `python server\seed_demo.py` (trong `server/`) | như trên |
| Desktop | `run_desktop.bat` | `cd desktop && python -m faceattend_desktop.app` |
| **Toàn bộ test Python** | `run_tests.bat` | `python -m pytest` (gốc dự án) |
| Test JS | `node --test "web/tests/*.test.js" "mobile/tests/*.test.js"` | như trên |
| Build + dịch ngược | (WSL/Git-Bash) `bash reverse-engineering/build.sh` | như trên |

## Quy tắc bắt buộc
1. **Mọi thay đổi logic phải kèm unit test**; `python -m pytest` phải xanh trước khi commit.
2. Logic nghiệp vụ chỉ nằm ở `server/`. Desktop/Web/App là client mỏng, chỉ gọi API.
3. Hàm thuần (không DOM, không Tk, không camera) tách ra `logic.py` / `utils.js` để test.
4. **Không commit ảnh khuôn mặt thật hay file `.db`**: đây là dữ liệu cá nhân (đã có `.gitignore`).
5. Sửa `att_codec.c` thì: chạy `build.sh` → copy sang `firmware/esp32cam/FaceAttendCam/` → cập nhật `attcodec_py.py` → test vi sai phải đạt.
6. Giao diện, tài liệu, thông báo lỗi viết **tiếng Việt**; tên biến/hàm viết tiếng Anh.
7. Quyết định kiến trúc mới thì thêm `decisions/ADR-xxx-*.md`; xong việc thì cập nhật `TASKS.md`.

## Việc tiếp theo
Xem `TASKS.md`, ưu tiên các mục **P1**.
