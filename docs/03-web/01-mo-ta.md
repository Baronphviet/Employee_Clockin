# Phần 3 – Web · 1. Tài liệu mô tả

## Mục đích
Trang quản trị cho **quản lý / phòng nhân sự**, mở bằng trình duyệt ở bất kỳ máy nào trong mạng: `http://<server>:8000/` (tự chuyển tới `/web/`).

## Chức năng
| Mã | Màn hình | Chức năng | Yêu cầu |
|---|---|---|---|
| W-01 | Tổng quan | 4 thẻ số liệu hôm nay (tổng NV, có mặt, đi muộn, vắng) + 12 lượt chấm công mới nhất | FR-10 |
| W-02 | Nhân viên | Tìm kiếm (gõ tới đâu lọc tới đó), thêm/sửa trong hộp thoại, kiểm tra dữ liệu ngay trên form, xoá có xác nhận | FR-08 |
| W-03 | Nhân viên → Khuôn mặt | Đăng ký mặt bằng webcam trình duyệt hoặc tải nhiều ảnh; xoá hết mẫu | FR-06, FR-08 |
| W-04 | Chấm công | Lọc khoảng ngày/nhân viên, gộp mỗi người một dòng mỗi ngày, tính số giờ làm, xuất CSV | FR-09 |
| W-05 | Báo cáo tháng | Ngày công, lần muộn, phút muộn, về sớm | FR-10 |
| W-06 | Chấm công thử | Webcam trình duyệt giả làm thiết bị: gửi ảnh mỗi 2 s, hiện kết quả + JSON thô (dùng khi demo và kiểm thử AI) | FR-05 |
| W-07 | Thiết bị & IoT | Trạng thái kết nối ThingsBoard, danh sách ESP32-CAM, 30 sự kiện telemetry gần nhất | FR-10, FR-11 |
| W-08 | Thanh bên | Người đăng nhập + vai trò, nút Đăng xuất, phiên bản server, backend att_codec, số mẫu mặt, chế độ IoT | – |
| W-09 | Đăng nhập (bản 2) | Hộp đăng nhập bắt buộc; menu hiện theo vai trò; token lưu trên trình duyệt 12 giờ | FR-13, FR-14 |
| W-10 | Nhân viên (bản 2) | Thêm cột hợp đồng, ca, thẻ RFID; form có ngày vào làm, lương, phụ cấp, số phép, UID thẻ; quản trị đổi quyền, đặt PIN, đặt lại mật khẩu | FR-15 |
| W-11 | Ca làm việc | Danh sách ca (thêm/sửa/xoá), lịch tuần của mọi người, bấm ô để đổi ca ngày đó | FR-17 |
| W-12 | Nghỉ phép | Đơn chờ duyệt (số đếm trên menu), Duyệt / Từ chối kèm lý do | FR-20 |
| W-13 | Bảng lương | Bảng lương tháng + tổng quỹ lương + xuất CSV | FR-21 |
| W-14 | Ra vào & RFID | Khu vực cửa (luật PIN/khuôn mặt/trong ca, ai được vào) + nhật ký 100 lượt gần nhất | FR-22, FR-24 |
| W-15 | Trang của tôi | Ca hôm nay, phép còn, công tháng, xin nghỉ, phiếu lương, lịch 7 ngày, đổi mật khẩu, đặt PIN | FR-19, FR-21 |
