# Phần 12 – Quản lý nhân viên + trạm phần cứng · 1. Tài liệu mô tả

## Mục đích
Phiên bản 1 chỉ **chấm công bằng khuôn mặt**. Phiên bản 2 biến hệ thống thành công cụ **quản lý nhân sự** có phần cứng riêng:
- ai được làm gì (đăng nhập, phân quyền),
- ai làm ca nào, ai được nghỉ (ca làm việc, nghỉ phép),
- cuối tháng trả bao nhiêu (bảng lương, hồ sơ mở rộng),
- ai được vào cửa nào, lúc nào (**trạm RFID + PIN + khuôn mặt + khoá cửa**).

Phần cứng chỉ làm **mô phỏng** (Wokwi + trạm ảo trên web), theo lựa chọn của nhóm. Mã firmware viết đúng chân linh kiện thật, có thể nạp vào ESP32 thật khi có linh kiện.

## Người dùng và vai trò
| Vai trò | Ai | Được làm |
|---|---|---|
| `ADMIN` (quản trị) | Phòng nhân sự / IT | Mọi thứ: thêm sửa xoá nhân viên, lương, ca, khu vực cửa, đổi quyền, đặt lại mật khẩu |
| `MANAGER` (trưởng phòng) | Trưởng mỗi phòng ban | Xem nhân viên, chấm công, bảng lương **của phòng mình**; duyệt nghỉ phép phòng mình; đổi ca từng ngày; đăng ký khuôn mặt |
| `EMPLOYEE` (nhân viên) | Mọi người | Chấm công cho **chính mình**, xin nghỉ, xem phiếu lương, lịch ca, đổi mật khẩu, đặt PIN cửa |
| Thiết bị | ESP32-CAM, trạm RFID | Gọi bằng API key (`X-Api-Key`), không có tài khoản người |

Tài khoản tạo tự động: `admin / admin123` ở lần chạy đầu; mỗi nhân viên có tài khoản `<mã NV> / 123456`. Cả hai bị nhắc đổi mật khẩu khi đăng nhập lần đầu.

## Chức năng (yêu cầu bổ sung FR-13 … FR-24)
| Mã | Chức năng | Ở đâu |
|---|---|---|
| FR-13 | Đăng nhập bằng mật khẩu, token hết hạn sau 12 giờ, đổi mật khẩu | Web, PWA, Desktop, App |
| FR-14 | Phân quyền 3 vai trò; trưởng phòng chỉ thấy phòng mình; nhân viên không chấm hộ người khác | Server |
| FR-15 | Hồ sơ mở rộng: ngày vào làm, loại hợp đồng (thử việc / chính thức / bán thời gian / đã nghỉ), lương cơ bản, phụ cấp, số ngày phép năm, thẻ RFID, PIN | Web, Desktop |
| FR-16 | Phòng ban + trưởng phòng (gán trưởng phòng thì tự lên quyền MANAGER) | Web |
| FR-17 | Ca làm việc (Hành chính 08–17, Ca sáng 06–14, Ca chiều 14–22, thêm được); ca mặc định mỗi người; đổi ca riêng một ngày | Web |
| FR-18 | Đi muộn / về sớm tính theo **ca của chính người đó** | Server |
| FR-19 | Đơn nghỉ: phép năm, ốm (có lương), việc riêng, không lương (không lương); kiểm tra trùng ngày, quá số phép, ngày cuối tuần | App, PWA, Web |
| FR-20 | Duyệt / từ chối đơn (không tự duyệt đơn của mình); ngày nghỉ được duyệt không tính là vắng | Web, Desktop |
| FR-21 | Bảng lương tháng + phiếu lương cá nhân + xuất CSV | Web, Desktop, App, PWA |
| FR-22 | Khu vực cửa: gắn trạm, yêu cầu PIN / khuôn mặt / trong giờ ca, danh sách người được vào; cửa chính quẹt thẻ = chấm công | Web |
| FR-23 | Trạm phần cứng: đọc thẻ RFID, nhập PIN, hiện kết quả trên OLED, mở khoá 5 giây, còi, báo động cửa bị mở trái phép | Wokwi, trạm ảo |
| FR-24 | Nhật ký ra vào + cảnh báo IoT (`access`, `access_alert`, `door_forced`, `leave_request`) | Web, Desktop, ThingsBoard |

## Kịch bản sử dụng chính
1. **Sáng đi làm:** Nhân viên quẹt thẻ ở *Cửa chính*. OLED hiện "Xin chao …, VAO 07:58 Dung gio, Phep con: 12 ngay". Relay mở khoá 5 giây và server ghi chấm công.
2. **Vào phòng server:** quẹt thẻ, nhập PIN, nhìn camera. Chỉ người có tên trong danh sách được vào, và chỉ trong giờ ca ±30 phút.
3. **Xin nghỉ:** Nhân viên mở App, chọn "Phép năm 2 ngày", gửi. Trưởng phòng thấy số đơn chờ trên Web và bấm Duyệt. Lịch ca của nhân viên hiện "Nghỉ: Phép năm", và hai ngày đó không bị tính vắng.
4. **Cuối tháng:** Quản trị mở *Bảng lương*, kiểm tra, xuất CSV gửi kế toán. Nhân viên xem phiếu lương của mình trên App.
5. **Sự cố:** Cửa bị mở khi chưa ai quẹt thẻ. Server ghi `FORCED`, đèn đỏ và còi ở trạm bật, ThingsBoard nhận cảnh báo `door_forced`.

## Ngoài phạm vi (ghi rõ để người sau không hiểu nhầm)
- Bảng lương **minh hoạ cho đề tài**: chưa trừ BHXH/BHYT/BHTN, thuế TNCN, chưa có tăng ca. Công thức ở tài liệu thiết kế, sửa trong `server/app/hr.py`.
- Chưa có ca qua đêm (ví dụ 22:00–06:00).
- Không có ngày lễ: chỉ T7, CN là ngày nghỉ.

## Ảnh màn hình
| Màn hình | Ảnh |
|---|---|
| Web · Bảng lương | ![](../images/v2_bang_luong.png) |
| Web · Ca làm việc + lịch tuần | ![](../images/v2_ca_lam_viec.png) |
| Web · Hồ sơ nhân viên mở rộng | ![](../images/v2_ho_so_nv.png) |
| Web · Trang của tôi (nhân viên) | ![](../images/v2_trang_cua_toi.png) |
| App PWA · 4 tab | ![](../images/v2_app_4_tab.png) |
| Trạm RFID ảo · báo động cửa | ![](../images/v2_tram_ao.png) |
