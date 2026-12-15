# Phần 12 – Quản lý nhân viên + trạm phần cứng · 2. Tài liệu thiết kế

## Kiến trúc
```
 Nhân viên (App/PWA) ─┐                         ┌─ ThingsBoard (MQTT: access, door_forced, leave_request…)
 Trưởng phòng (Web) ──┼─ Bearer token ─► FastAPI server ─┤
 Quản trị (Web/Desktop)┘                 │  auth.py  hr.py  access.py  attendance.py
                                          │            SQLite
 ESP32-CAM ─────────── X-Api-Key ─────────┤
 Trạm RFID (ESP32+RC522+OLED+keypad+relay)┘  (Wokwi qua MQTT + wokwi_bridge.py, hoặc trạm ảo web gọi thẳng HTTP)
```
Thiết kế giữ nguyên nguyên tắc ADR-004: **một API cho mọi giao diện**. Logic nghiệp vụ nằm ở server; các giao diện chỉ hiển thị.

## Module mới ở server
| File | Trách nhiệm | Lớp chính |
|---|---|---|
| `server/app/auth.py` | Băm mật khẩu, token, vai trò, phạm vi dữ liệu | `AuthService` |
| `server/app/hr.py` | Phòng ban, ca, nghỉ phép, bảng lương | `HRService` |
| `server/app/access.py` | Khu vực cửa, quyết định ra vào, nhật ký, báo động | `AccessService` |
| `server/app/attendance.py` | (sửa) nhận `shift_resolver`, `leave_resolver` để tính muộn theo ca riêng và trừ người nghỉ phép khỏi "vắng" | `AttendanceService` |
| `server/app/db.py` | (sửa) 8 bảng mới + tự nâng cấp CSDL cũ bằng `ALTER TABLE` | `Database._migrate` |

## CSDL (thêm)
| Bảng | Cột chính |
|---|---|
| `employees` (thêm cột) | `hire_date, contract_type, base_salary, allowance, rfid_uid` (UNIQUE), `pin_hash, annual_leave_days, shift_id` |
| `users` | `username` UNIQUE, `password_hash, role, employee_id, active, must_change` |
| `departments` | `name` UNIQUE, `manager_id` |
| `shifts` | `name, start, end` (phút trong ngày), `grace` |
| `shift_overrides` | `(employee_id, day)` khoá chính, `shift_id` |
| `leave_requests` | `type, day_from, day_to, days, reason, status, approver_id, note, created_at, decided_at` |
| `zones` | `name, device_id, camera_id, require_face, require_pin, only_in_shift, is_entrance, all_staff` |
| `zone_permissions` | `(zone_id, employee_id)` |
| `access_logs` | `ts, zone_id, employee_id, uid, method, result, reason, device_id` |

**Nâng cấp CSDL cũ:** `Database._migrate()` đọc `PRAGMA table_info(employees)` và thêm các cột còn thiếu, nên file `faceattend.db` của bản 1 dùng tiếp được, không mất dữ liệu.

## Đăng nhập và bảo mật
- **Mật khẩu:** PBKDF2-HMAC-SHA256, 120 000 vòng, muối 16 byte, lưu dạng `pbkdf2$vòng$muối$băm`. So sánh bằng `hmac.compare_digest` để chống tấn công đo thời gian. PIN cửa dùng cùng hàm nhưng 20 000 vòng, để trạm nhận phản hồi nhanh.
- **Token:** `user_id.hết_hạn.chữ_ký`, trong đó chữ ký là HMAC-SHA256 bằng khoá bí mật (`FA_SECRET`, hoặc tự sinh vào `server/data/secret.key`). Token không lưu trong CSDL. Muốn thu hồi mọi token thì đổi khoá.
- **Phạm vi:** `can_see_employee(user, emp)`: ADMIN thấy tất cả, MANAGER thấy phòng mình, EMPLOYEE chỉ thấy chính mình. Mọi endpoint đọc dữ liệu nhân viên đều qua hàm này.
- **Chống chấm hộ:** với vai trò EMPLOYEE, `/api/recognize` chỉ ghi công khi khuôn mặt nhận ra đúng là người đang đăng nhập. Nếu là người khác, server trả `not_you: true` và không ghi.
- **Họ tên không qua broker công cộng:** bridge Wokwi thay tên bằng mã nhân viên trước khi gửi lên MQTT.

### Ma trận quyền (rút gọn)
| Endpoint | ADMIN | MANAGER | EMPLOYEE | Thiết bị |
|---|---|---|---|---|
| `POST /api/auth/login`, `/api/health` | ✓ | ✓ | ✓ | ✓ |
| `/api/me/*` (chấm công, phép, phiếu lương, lịch) | ✓ | ✓ | ✓ | |
| `GET /api/employees`, `/attendance`, `/reports/*`, `/payroll`, `/leaves`, `/access/logs` | tất cả | phòng mình | | |
| `POST /api/leaves/{id}/decide` | ✓ | phòng mình, không tự duyệt | | |
| `POST/PUT/DELETE /api/employees`, `/shifts`, `/zones`, `/departments`, đổi quyền | ✓ | | | |
| `PUT /api/employees/{id}/pin` | ✓ | | chỉ của mình | |
| `/api/devices/{id}/frame`, `/face-check`, `/api/access/scan`, `/api/access/door` | | | | API key |

## Ca làm việc
Thứ tự ưu tiên để xác định ca của một người trong một ngày: **đổi ca riêng ngày đó → ca mặc định của người đó → giờ chung của công ty** (`FA_SHIFT_START/END/GRACE`). Ca được lưu bằng phút trong ngày, và bắt buộc `start < end` (chưa hỗ trợ ca qua đêm).

## Nghỉ phép
- Số ngày tính bằng ngày T2–T6 trong khoảng (`weekdays_between`).
- Từ chối khi: loại sai, ngày ngược, toàn cuối tuần, **trùng** một đơn đang chờ hoặc đã duyệt (409), phép năm vượt số còn lại (tính cả đơn đang chờ).
- Trạng thái: `PENDING → APPROVED | REJECTED`. Người gửi có thể huỷ khi còn `PENDING` (thành `CANCELLED`).
- Phép năm và ốm **có lương**; việc riêng và không lương thì không.

## Bảng lương
```
standard_days = số ngày T2–T6 của tháng
daily_rate    = base_salary / standard_days
net_salary    = làm_tròn_nghìn( daily_rate × (days_present + paid_leave) + allowance − late_minutes × FA_LATE_PENALTY )
```
`FA_LATE_PENALTY` mặc định 1 000 đ/phút. Với tháng đang chạy, cột "vắng" chỉ đếm tới hôm nay. Ví dụ đã kiểm thử: lương 22 000 000, tháng 12/2026 có 23 ngày chuẩn, đi làm 3 ngày (muộn 20 phút), nghỉ phép năm 2 ngày, phụ cấp 1 000 000 → 22 000 000/23 × 5 + 1 000 000 − 20 000 = **5 763 000 đ**.

## Kiểm soát ra vào: quyết định của `AccessService.scan`
```
quẹt thẻ ─► trạm có gắn khu vực? ─không─► DENIED "Tram chua gan khu vuc"
            thẻ có chủ?            ─không─► DENIED "THE KHONG HOP LE"  (3 lần/60 s ⇒ access_alert)
            còn làm việc?          ─không─► DENIED
            được vào khu vực?      ─không─► DENIED "KHONG CO QUYEN"
            only_in_shift: trong ca ±30 phút? ─không─► DENIED "NGOAI GIO CA"
            require_pin: có PIN?   ─chưa─► NEED_PIN ; sai ─► DENIED "SAI PIN"
            require_face: có khuôn mặt của đúng người qua camera của khu vực trong 20 s? ─chưa─► NEED_FACE
            ─► GRANTED: mở khoá 5 s; nếu is_entrance thì ghi chấm công; OLED hiện phép còn lại
```
**Báo động cửa:** trạm báo `door(open=1)`. Nếu trong 10 giây trước đó không có lượt mở khoá hợp lệ, server ghi `FORCED`, gửi `door_forced` lên ThingsBoard và trả `alert: true` để trạm bật đèn đỏ và còi.

**Khuôn mặt cho cửa** dùng endpoint riêng `/api/devices/{camera}/face-check`. Endpoint này nhận diện nhưng **không ghi chấm công**, chỉ ghi nhớ "người X vừa đứng trước camera Y" trong 20 giây.

## Phần cứng trạm (mô phỏng)
| Linh kiện | Giao tiếp | Chân ESP32 | Ghi chú |
|---|---|---|---|
| RC522 (MFRC522) | SPI | SS 5, SCK 18, MOSI 23, MISO 19, RST 4, nguồn **3,3 V** | RC522 không chịu 5 V |
| OLED SSD1306 128×64 | I2C 0x3C | SDA 21, SCL 22 | 21 ký tự × 5 dòng; server gửi chữ không dấu (`ascii_line`) |
| Bàn phím 4×4 | ma trận | hàng 13, 14, 27, 26 · cột 25, 33, 32, 15 | tránh GPIO12 (chân strapping điện áp flash) |
| Relay khoá cửa | số | 16 | relay NO nối LED "KHOA MO" để thấy trạng thái |
| Còi | PWM `tone()` | 17 | |
| Công tắc cửa (reed) | vào số | 34 | chân chỉ-vào, gạt lên 3,3 V / GND |
| LED báo động | số | 2 | |

Máy trạng thái của trạm: `IDLE → WAIT_REPLY → (ENTER_PIN → WAIT_REPLY) → SHOW → IDLE`. Firmware (`firmware/station/sketch.ino`) và trạm ảo (`web/js/stationsim.js`) dùng **cùng** máy trạng thái này, nên unit test của trạm ảo cũng kiểm tra logic của firmware.

### Giao thức MQTT (Wokwi ⇄ bridge)
| Topic (`faceattend/<TOPIC_ID>/station/<id>/…`) | Hướng | Nội dung |
|---|---|---|
| `scan` | trạm → bridge | `{"uid":"01:02:03:04","pin":"1234"}` (PIN có khi đã nhập) |
| `door` | trạm → bridge | `{"open":1}` / `{"open":0}` |
| `reply` | bridge → trạm | `{"decision","lines":[≤4 dòng],"unlock_ms","alert"?}` (họ tên đã đổi thành mã NV) |

## Quyết định thiết kế (ADR-007)
Dùng token HMAC tự viết, không dùng JWT/OAuth. Lý do: không thêm thư viện, dễ đọc cho người làm tiếp, đủ cho mạng LAN của đề tài. Nhược điểm: không có refresh token và không thu hồi từng token. Khi triển khai thật nên thay bằng OAuth2/OIDC (xem `.ai/decisions/ADR-007-dang-nhap-token-hmac.md`).
