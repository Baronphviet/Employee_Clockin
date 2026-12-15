# Phần 12 – Quản lý nhân viên + trạm phần cứng · 4. Tài liệu kiểm thử

Chạy tất cả: `run_tests.bat` (Python) và `node --test web/tests/*.test.js mobile/tests/*.test.js` (JS). Dart chạy trên GitHub Actions (`flutter test`).

## Server – unit test (`server/tests`)
| ID | File | Kiểm tra | Kết quả |
|---|---|---|---|
| HR-A01 | test_auth | Băm/kiểm mật khẩu PBKDF2, chuỗi rác không làm sập | Đạt |
| HR-A02 | test_auth | Đăng nhập đúng/sai, admin bị nhắc đổi mật khẩu | Đạt |
| HR-A03 | test_auth | Tài khoản mặc định nhân viên `NV1/123456` | Đạt |
| HR-A04 | test_auth | Token: hợp lệ, **bị sửa 1 ký tự**, **hết hạn sau 12 giờ**, chuỗi rác | Đạt |
| HR-A05 | test_auth | Đổi mật khẩu: sai mật khẩu cũ, mật khẩu < 6 ký tự | Đạt |
| HR-A06 | test_auth | Phạm vi: trưởng phòng thấy phòng mình, nhân viên chỉ thấy mình, vai trò lạ bị chặn | Đạt |
| HR-H01 | test_hr | Đếm ngày làm việc T2–CN = 5 | Đạt |
| HR-H02 | test_hr | Ưu tiên ca: đổi ca ngày > ca riêng > ca công ty; bỏ đổi ca | Đạt |
| HR-H03 | test_hr | Đi muộn tính theo ca riêng (Ca sáng 06:20 = muộn 20 phút) | Đạt |
| HR-H04 | test_hr | Ca sai: qua đêm, sai định dạng, trùng tên | Đạt |
| HR-H05 | test_hr | Vòng đời đơn phép: tạo → trùng ngày 409 → duyệt → số dư → không duyệt lại | Đạt |
| HR-H06 | test_hr | Luật đơn: toàn cuối tuần, ngày ngược, vượt 12 ngày, loại sai, huỷ | Đạt |
| HR-H07 | test_hr | Báo cáo ngày: người nghỉ phép không bị tính vắng | Đạt |
| HR-H08 | test_hr | **Công thức lương** khớp ví dụ trong tài liệu thiết kế (5 763 000 đ) | Đạt |
| HR-X01…X11 | test_access | Bỏ dấu OLED; cửa chính mở + chấm công; thẻ lạ + cảnh báo 3 lần; trạm chưa gắn; không có quyền; PIN rồi khuôn mặt (khuôn mặt hết hạn sau 20 s); khuôn mặt từ camera khác bị từ chối; ngoài giờ ca; đã nghỉ việc; cửa bị cạy và cửa mở sau khi quẹt; thêm/sửa/xoá khu vực | Đạt |

## Server – kiểm thử API tích hợp (`server/tests/test_api_v2.py`)
| ID | Kịch bản | Kết quả |
|---|---|---|
| HR-I01 | Không token / token rác → 401; `/api/health` vẫn mở | Đạt |
| HR-I02 | Nhân viên không xem được danh sách, không thêm được nhân viên; `/api/me` không lộ `pin_hash` | Đạt |
| HR-I03 | Trưởng phòng IT chỉ thấy NV phòng IT, không xem/sửa được phòng khác | Đạt |
| HR-I04 | Nhân viên xin phép → trưởng phòng thấy đơn chờ → nhân viên **không tự duyệt** (403) → trưởng phòng duyệt → số dư giảm | Đạt |
| HR-I05 | Bảng lương + CSV có BOM cho Excel; phiếu lương cá nhân; nhân viên bị chặn bảng lương chung | Đạt |
| HR-I06 | Ca: tạo, chặn ca qua đêm (422), đổi ca ngày, lịch tuần | Đạt |
| HR-I07 | Thẻ RFID trùng → 409, UID được chuẩn hoá; PIN sai định dạng 422 | Đạt |
| HR-I08 | Trạm: thiếu API key 401; quẹt thẻ cửa chính ghi chấm công; cửa bị cạy; nhật ký đúng thứ tự | Đạt |
| HR-I09 | Luồng đủ: NEED_FACE → `/face-check` → GRANTED, và face-check **không** ghi chấm công | Đạt |
| HR-I10 | Nhân viên giơ mặt người khác → `not_you`, không ghi công | Đạt |
| HR-I11 | Đổi mật khẩu xong, mật khẩu cũ bị từ chối | Đạt |

## Trạm phần cứng (`firmware/tests/test_station.py`)
| ID | Kiểm tra | Kết quả |
|---|---|---|
| ST-01 | `diagram.json` có đủ 7 loại linh kiện | Đạt |
| ST-02 | **Mọi dây trong diagram.json khớp `#define PIN_…` trong sketch** (18 chân) và RC522 cấp 3,3 V | Đạt |
| ST-03 | Không trùng chân, không dùng chân flash 6–11, cảm biến cửa ở chân chỉ-vào | Đạt |
| ST-04 | Topic và thư viện trong sketch khớp bridge và `libraries.txt` | Đạt |
| ST-12 | Sketch không dùng tên trùng thư viện Arduino (`IDLE`, `alarm`…) – lỗi thật lúc biên dịch lần đầu | Đạt |
| ST-05…11 | Bridge: GRANTED **ẩn họ tên** (thay bằng mã NV), chuyển PIN, NEED_FACE → webcam → quẹt lại, không có webcam → DENIED, gói tin lỗi / server 401, báo động cửa, vẫn không nhận ra mặt → DENIED | Đạt |

## Giao diện – JS (`web/tests/hr.test.js`, `stationsim.test.js`, `mobile/tests`)
| ID | Kiểm tra | Kết quả |
|---|---|---|
| UI-01 | `formatMoney` (12.500.000 ₫, số âm, 0) | Đạt |
| UI-02 | Menu theo vai trò (nhân viên chỉ có "Trang của tôi" + "Chấm công thử") | Đạt |
| UI-03 | Chuẩn hoá UID giống server (`1:2:3:4` → `01:02:03:04`) | Đạt |
| UI-04 | PIN, đếm ngày làm việc, kiểm tra đơn nghỉ phía client | Đạt |
| UI-05 | Nhãn tiếng Việt (loại phép, trạng thái, hợp đồng, vai trò, kết quả ra vào) | Đạt |
| SS-01…09 | Trạm ảo: thẻ preset; GRANTED mở rồi tự đóng relay; chống quẹt trùng; NEED_PIN (xoá số, chưa đủ 4 số không gửi); NEED_FACE; huỷ/hết giờ PIN; báo động cửa; lỗi server; không nhận ra mặt → TỪ CHỐI (lỗi tìm thấy khi chạy thử trên Windows) | Đạt |
| PW-04, 05 | PWA: phiếu lương 9 dòng, dòng lịch ca | Đạt |

## Desktop (`desktop/tests`)
Client gửi `Authorization: Bearer` sau khi đăng nhập, 401 trước khi đăng nhập, duyệt đơn; hàm hiển thị tiền/đơn/lương/nhật ký; chặn tài khoản nhân viên mở Desktop. **Đạt.**

## Kiểm thử giao diện bằng trình duyệt (Playwright, chụp màn hình)
Đăng nhập admin → 6 màn hình (Tổng quan, Nhân viên, Ca, Nghỉ phép, Bảng lương, Ra vào) → hộp sửa nhân viên → đăng xuất → đăng nhập NV003 → Trang của tôi; PWA 4 tab ở khổ 400 px; trạm ảo: thẻ xanh dương → MỞ CỬA, thẻ vàng ngoài giờ ca → TỪ CHỐI, cửa mở trái phép → CẢNH BÁO. **Không có lỗi JavaScript.**

## Chạy thật trên Wokwi (13/12/2026)
| Kịch bản | Kết quả trên Wokwi | Nhật ký server |
|---|---|---|
| Biên dịch lần 1 | **Lỗi**: `'IDLE' conflicts with a previous declaration` (Keypad.h có enum KeyState IDLE) và `'bool alarm' redeclared` (unistd.h có hàm alarm) | – |
| Sửa: đổi tên trạng thái thành `ST_IDLE…`, biến `alarmOn`; thêm test ST-12 chặn các tên này | Biên dịch đạt, `WiFi OK`, `MQTT OK` | – |
| Thẻ xanh dương ở station-01 | OLED `MO CUA`, `Xin chao NV001` (không lộ họ tên), relay đóng 5 s | 12:17:08 Cửa chính – Mở cửa |
| Phím A → station-02, thẻ xanh dương, PIN 1234 # | `NEED_PIN` → nhập PIN → bridge chụp webcam → không nhận ra mặt → `DENIED` | 12:17:52 Chờ PIN, 12:18:11 Chờ khuôn mặt |
| Gạt công tắc cửa khi chưa quẹt | LED đỏ, OLED `!!! CANH BAO !!!`, còi | 12:18:22 Cửa bị cạy |

Lưu ý khi thử: phím trên bàn phím Wokwi cần **giữ chuột khoảng nửa giây**; bấm quá nhanh thì thư viện Keypad không kịp nhận.

## Chưa kiểm thử được (ghi rõ)
- App Flutter: test Dart và `flutter analyze` chạy trên GitHub Actions khi push.
- Giao diện Desktop (Tkinter) chạy thử trên Windows.
