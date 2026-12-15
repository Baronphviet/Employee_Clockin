# Hướng dẫn sử dụng & Kịch bản Demo hệ thống FaceAttend-IoT

Tài liệu này hướng dẫn đầy đủ từ bước **khởi động ban đầu**, **cách tắt demo sạch sẽ**, đến **kịch bản demo chi tiết theo từng luồng hoạt động** của hệ thống **FaceAttend-IoT**.

---

## Mục lục
1. [Chuẩn bị & Khởi động hệ thống từ đầu](#1-chuẩn-bị--khởi-động-hệ-thống-từ-đầu)
2. [Cách tắt toàn bộ demo đúng cách (Không bị kẹt cổng hay camera)](#2-cách-tắt-toàn-bộ-demo-đúng-cách-không-bị-kẹt-cổng-hay-camera)
3. [Bảng thông tin mẫu & Phím tắt mạch Wokwi (TFT màu)](#3-bảng-thông-tin-mẫu--phím-tắt-mạch-wokwi-tft-màu)
4. [Cách Demo chi tiết theo từng luồng hoạt động](#4-cách-demo-chi-tiết-theo-từng-luồng-hoạt-động)
5. [Kiểm thử tự động & Xử lý sự cố thường gặp](#5-kiểm-thử-tự-động--xử-lý-sự-cố-thường-gặp)

---

## 1. Chuẩn bị & Khởi động hệ thống từ đầu

> [!IMPORTANT]
> **Nguyên tắc vàng**: Mọi lệnh dưới đây luôn chạy tại **thư mục gốc dự án** (`~/Downloads/FaceAttend`), **không cần `cd server`** để tránh lỗi không tìm thấy `.venv/bin/python` hoặc `scripts/wokwi_bridge.py`.

### 1.1. Cài đặt môi trường (chỉ làm 1 lần đầu tiên)
- **Linux / macOS**:
  ```bash
  cd ~/Downloads/FaceAttend
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  python server/seed_demo.py    # (Tuỳ chọn) Tạo 5 nhân viên & dữ liệu mẫu
  ```
- **Windows**: Bấm đúp `setup.bat` một lần.

### 1.2. Khởi chạy hệ thống (mở 2 Terminal ở thư mục gốc)

#### Terminal 1 — Khởi chạy Backend Server (FastAPI + AI + SQLite)
- **Linux / macOS**:
  ```bash
  cd ~/Downloads/FaceAttend
  .venv/bin/python -m uvicorn asgi:app --app-dir server --host 0.0.0.0 --port 8000
  ```
- **Windows**: Bấm đúp `run_server.bat`.
- **Dấu hiệu thành công**: Terminal hiện `Uvicorn running on http://0.0.0.0:8000` và khi mở `http://127.0.0.1:8000/api/health` thấy `"status": "ok"`, `"liveness": "active+passive"`.

#### Terminal 2 — Khởi chạy Cầu nối Wokwi (`wokwi_bridge.py`)
- **Linux / macOS**:
  ```bash
  cd ~/Downloads/FaceAttend
  .venv/bin/python -u scripts/wokwi_bridge.py --topic faceattend-do81edp
  ```
- **Windows**: Bấm đúp `run_wokwi_bridge.bat`.
- **Dấu hiệu thành công**: Terminal hiện:
  `Đã kết nối broker.hivemq.com, đang nghe faceattend/faceattend-do81edp/* -> http://127.0.0.1:8000`
  *(Bridge chỉ mở webcam đúng khoảnh khắc Wokwi yêu cầu chụp, nên hoàn toàn không tranh giành camera với trình duyệt Web).*

### 1.3. Mở 2 cửa sổ trình diễn song song
1. **Cửa sổ 1 — Web Quản trị (vai trò Quản trị viên duy nhất)**: `http://127.0.0.1:8000/web/` (đăng nhập `admin` / `admin123`).
2. **Cửa sổ 2 — Mạch phần cứng All-in-One trên Wokwi**: Mở project Wokwi của nhóm (`https://wokwi.com/projects/483444973118704641` hoặc nạp 3 file trong `firmware/station/` gồm `sketch.ino`, `diagram.json`, `libraries.txt`) → bấm nút **Start Simulation** (nút Play xanh) → chờ màn hình màu **TFT ILI9341 320×240** hiện `FACEATTEND station-01` và chấm xanh `MQTT:ON`.
3. *(Tuỳ chọn)* **App Desktop Tkinter**:
   ```bash
   cd ~/Downloads/FaceAttend/desktop
   ../.venv/bin/python -m faceattend_desktop.app
   ```

---

## 2. Cách tắt toàn bộ demo đúng cách (Không bị kẹt cổng hay camera)

Khi kết thúc buổi demo hoặc trước khi khởi động lại, tắt lần lượt theo 4 bước sau:

1. **Tắt Camera trên Web Kiosk** (nếu đang bật): Bấm nút **Tắt camera** (hoặc chuyển sang tab khác) để giải phóng `/dev/video0`.
2. **Dừng mô phỏng Wokwi**: Bấm nút **Stop** (hình vuông) trên thanh điều khiển Wokwi.
3. **Tắt Cầu nối Wokwi (Terminal 2)**: Nhấn **`Ctrl + C`** trong Terminal 2.
4. **Tắt Backend Server (Terminal 1)**: Nhấn **`Ctrl + C`** trong Terminal 1.

### Kiểm tra nhanh trên Linux nếu lỡ bị lỗi `Address already in use` (cổng 8000)
```bash
# Xem tiến trình đang giữ cổng 8000 hoặc webcam
ss -tlnp | grep 8000
fuser -v /dev/video*

# Dừng sạch tiến trình cũ (nếu có) trước khi chạy lại
pkill -f "uvicorn asgi:app"
pkill -f "wokwi_bridge.py"
```

---

## 3. Bảng thông tin mẫu & Phím tắt mạch Wokwi (TFT màu)

| Thành phần | Giá trị dùng khi Demo |
|---|---|
| **Tài khoản Quản trị Web / Desktop** | `admin` / `admin123` |
| **Nhân viên `NV001` (vào cả `station-01` & `station-02`)** | Thẻ RFID: `01:02:03:04` · PIN: `1234` |
| **Nhân viên `NV002` (chỉ vào `station-01`)** | Thẻ RFID: `11:22:33:44` · PIN: `1234` |
| **Nhân viên `NV003` (vào cả `station-01` & `station-02`)** | Thẻ RFID: `55:66:77:88` · PIN: `1234` |
| **Topic MQTT Wokwi ↔ Bridge** | `faceattend/faceattend-do81edp` |

### Giao diện & phím tắt trên mạch Wokwi All-in-One (`TFT ILI9341 320×240`)
- **Màn hình màu TFT ILI9341**:
  - **Thanh Header Teal**: tên hệ thống, trạm hiện tại (`station-01` / `station-02`), đèn trạng thái `MQTT:ON`.
  - **Thẻ trung tâm đổi màu theo ngữ cảnh**: Xanh dương (*Chờ quét / Camera AI*), Xanh lá (*Mở cửa thành công*), Vàng (*Đang xử lý / Nhập PIN*), Đỏ (*Từ chối / Giả mạo / Báo động cạy cửa*).
  - **3 ô thống kê phía dưới**: `HOP LE` · `TU CHOI` · `CUA` (`DONG` / `MO` / `BAO!`).
- **Phím tắt trên bàn phím 4×4**:
  - **`A`**: Chuyển trạm `station-01` (Cửa chính) ↔ `station-02` (Phòng server).
  - **`C`**: Chụp ảnh bằng **Camera AI** (nháy đèn `CAM FLASH`, gửi gói `att_codec` qua MQTT để bridge chụp webcam máy tính).
  - **`D`**: Xem IP và trạng thái kết nối MQTT.
  - **`0–9`, `#`, `*`**: Nhập mã PIN khi trạm yêu cầu (`#` gửi, `*` huỷ).
- **Cảm biến `PIR`** (`GPIO35`): Bấm *Simulate motion* để tự động kích hoạt Camera AI.
- **Công tắc `Cua`** (`GPIO34`): Gạt mở khi cửa chưa xác thực để kích hoạt báo động `FORCED`.

---

## 4. Cách Demo chi tiết theo từng luồng hoạt động

### Luồng 1 — Quản lý nhân viên & Đăng ký khuôn mặt
1. Đăng nhập `http://127.0.0.1:8000/web/` (`admin` / `admin123`).
2. Vào mục **Nhân viên** → bấm **+ Thêm nhân viên** (hoặc dùng `NV001`).
3. Bấm **Khuôn mặt** trên dòng nhân viên → đưa mặt vào giữa **khung oval** → chụp **3–5 ảnh** ở góc hơi khác nhau (hoặc tải ảnh lên).
4. Bấm **Sửa** → gán **Thẻ RFID** (`01:02:03:04`) và **Đặt PIN cửa RFID** (`1234`) để dùng đồng bộ với Wokwi.

### Luồng 2 — Chấm công khuôn mặt & Đối chứng Chống giả mạo 2 tầng (Web Kiosk)
Vào mục **Chấm công (Webcam)** → bấm **Bật camera** (đảm bảo tích **Xác thực người thật (Liveness)**):

1. **Test 1 — Đưa ảnh giả mạo (điện thoại / ảnh in) vào khung oval**:
   - Giữ hoặc nghiêng nhẹ điện thoại trước camera.
   - Hệ thống kiểm tra song song 2 tầng: **Passive** (phản quang màn hình, viền khung điện thoại `bezel`, độ phẳng sắc độ/phổ FFT) và **Active 3D** (yêu cầu xoay đầu thực `|delta_yaw| >= 0.15` & biến thiên khoảng cách 2 mắt, không cho phép dịch ảnh phẳng).
   - **Kết quả**: Viền khung chuyển **ĐỎ**, từ chối chấm công. Nếu thử giả mạo 2 lần liên tiếp, hệ thống tự **tạm khoá 5 giây** (`cooldown_spoof`).
2. **Test 2 — Người thật chấm công hợp lệ**:
   - Đưa mặt thật vào giữa khung oval (hệ thống tự kiểm tra khoảng cách và ánh sáng qua `/api/liveness/frame-check`).
   - Khi thấy mũi tên xanh dương (`← QUAY NHẸ ĐẦU SANG TRÁI` hoặc `QUAY NHẸ ĐẦU SANG PHẢI →`), quay nhẹ đầu theo đúng hướng.
   - **Kết quả**: Viền khung chuyển **XANH LÁ**, ghi công và hiển thị **đếm ngược 5 giây** nghỉ rõ ràng trước khi quét lượt tiếp theo.

### Luồng 3 — Demo phần cứng nhúng tổng thể trên Wokwi (TFT màu ILI9341)
Chuyển sang cửa sổ Wokwi đang chạy:

1. **Quẹt thẻ RFID ở Cửa chính (`station-01`)**:
   - Bấm vào đầu đọc **MFRC522** → quẹt UID `01:02:03:04`.
   - Màn hình TFT chuyển khung **XANH LÁ** (`MO CUA (RFID)`), Relay đóng mở LED xanh `KHOA MO` trong 5 giây, `HOP LE` tăng lên 1; Web tab **Ra vào & RFID** và **Bảng chấm công** cập nhật ngay.
2. **Kích hoạt Camera AI từ phần cứng**:
   - Tắt camera bên Web (để nhường `/dev/video0` cho bridge), sau đó bấm phím **`C`** hoặc kích hoạt cảm biến **PIR** trên Wokwi.
   - Đèn `CAM FLASH` nháy sáng, bridge chụp webcam gửi server AI nhận diện và phản hồi kết quả trực tiếp lên màn hình màu TFT (Xanh lá nếu hợp lệ, Đỏ nếu giả mạo/không nhận ra).
3. **Xác thực đa lớp ở Phòng server (`station-02`)**:
   - Bấm phím **`A`** để chuyển trạm sang `station-02`.
   - Quẹt thẻ `01:02:03:04` → TFT chuyển vàng **`NHAP MA PIN`** → bấm **`1 2 3 4 #`** trên bàn phím 4×4 → bridge kiểm tra khuôn mặt → mở cửa.
4. **Báo động mở cửa trái phép**:
   - Gạt công tắc **Cua (`GPIO34`)** khi chưa quẹt thẻ → đèn đỏ `BAO DONG` sáng, còi kêu, TFT chuyển đỏ **`CANH BAO CAY CUA!`** và Web ghi sự kiện `CẠY CỬA`.

### Luồng 4 — Bảng chấm công, Nghỉ có phép thủ công & Thống kê tháng
1. Vào **Bảng chấm công**:
   - Bấm lọc nhanh **Hôm nay** / **7 ngày qua** / **Tháng này**; tìm kiếm theo tên/mã, lọc phòng ban và trạng thái.
   - Bấm **+ Ghi nhận nghỉ có phép** → chọn nhân viên, loại nghỉ (*Phép năm* / *Nghỉ ốm*), ngày nghỉ, lý do → lưu → kiểm tra dòng `Nghỉ có phép` hiển thị ngay trên bảng (có nút **Xoá phép**).
   - Bấm **+ Chấm công thủ công** để bổ sung giờ quét khi cần, hoặc **Xuất CSV** để mở trên Excel.
2. Vào **Thống kê tháng**:
   - Xem 4 thẻ KPI (*Tổng ngày có mặt*, *Tổng ngày nghỉ phép*, *Tổng lượt đi muộn*, *Tỷ lệ đúng giờ*), lọc phòng ban và xem cột thanh **Tỷ lệ đúng giờ**.

### Luồng 5 — Quản trị tài khoản Admin & Giao diện
1. Vào **Quản trị viên**: bấm **+ Tạo quản trị viên** tạo thêm tài khoản mới, thử chức năng **Đặt MK**, **Khoá / Mở**, **Xoá** (tự bảo vệ không cho tự xoá chính mình).
2. Bấm nút **Chế độ Tối / Chế độ Sáng** trên thanh topbar để chuyển đổi 2 giao diện mượt mà.
3. Vào **Thiết bị & Wokwi**: theo dõi trạng thái các thiết bị Wokwi đã gửi dữ liệu về server.

---

## 5. Kiểm thử tự động & Xử lý sự cố thường gặp

### Chạy toàn bộ bộ test tự động
```bash
cd ~/Downloads/FaceAttend
.venv/bin/python -m pytest -q
node --test "web/tests/*.test.js"
```

### Xử lý sự cố thường gặp
| Hiện tượng | Nguyên nhân & Cách khắc phục |
|---|---|
| Web báo không bật được camera | Kiểm tra chắc chắn truy cập qua `http://127.0.0.1:8000/web/` (hoặc `localhost`), và không có app khác đang giữ `/dev/video0` (`fuser -v /dev/video*`). |
| Wokwi báo `MAT KET NOI BRIDGE` | Đảm bảo `scripts/wokwi_bridge.py` đang chạy ở Terminal 2, `TOPIC_ID` trùng `--topic faceattend-do81edp`, và Server `:8000` đang mở. |
| Server báo `address already in use` | Cổng `8000` đã có server chạy sẵn. Kiểm tra bằng `curl http://127.0.0.1:8000/api/health` hoặc chạy `pkill -f "uvicorn asgi:app"` nếu muốn khởi động lại từ đầu. |
| Giao diện vẫn hiện bản cũ | Xoá cache trình duyệt bằng `Ctrl + Shift + R` (server đã bật `Cache-Control: no-store`). |
