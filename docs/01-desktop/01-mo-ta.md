# Phần 1 – Desktop · 1. Tài liệu mô tả

## Mục đích
Ứng dụng chạy trên máy tính Windows đặt ở quầy lễ tân/bảo vệ. Có hai vai trò:
1. **Kiosk chấm công**: dùng webcam của máy tính thay cho ESP32-CAM (dự phòng khi thiết bị hỏng, hoặc dùng ở chi nhánh nhỏ).
2. **Công cụ quản trị offline-first**: quản lý nhân viên, chụp đăng ký khuôn mặt ngay tại chỗ, xem và xuất bảng công.

## Người dùng
Bảo vệ, lễ tân (kiosk); nhân sự, quản trị (quản lý).

## Chức năng
| Mã | Chức năng | Yêu cầu hệ thống |
|---|---|---|
| D-01 | Bật/tắt webcam, hiển thị hình ảnh trực tiếp (lật gương) | FR-01 |
| D-02 | Tự gửi khung hình nhận diện mỗi 1,5 s, hiện tên và trạng thái theo màu (xanh/cam/đỏ/lam) | FR-05, FR-07 |
| D-03 | Nhật ký các lượt quét thành công trong phiên | FR-10 |
| D-04 | Danh sách nhân viên, tìm kiếm, thêm/sửa/xoá, kiểm tra dữ liệu nhập | FR-08 |
| D-05 | Đăng ký khuôn mặt: chụp từ webcam hoặc chọn nhiều file ảnh; báo chất lượng ảnh | FR-06, FR-08 |
| D-06 | Bảng chấm công theo khoảng ngày + nhân viên, tô màu dòng muộn/về sớm | FR-09 |
| D-07 | Xuất CSV (mở được bằng Excel tiếng Việt) | FR-09 |
| D-08 | Báo cáo tháng | FR-10 |
| D-09 | Thanh trạng thái: người đăng nhập, phiên bản server, backend att_codec, số mẫu mặt, chế độ IoT | – |
| D-10 | (Bản 2) Hộp đăng nhập khi mở app; chỉ quản trị / trưởng phòng được dùng Desktop | FR-13, FR-14 |
| D-11 | (Bản 2) Tab *Duyệt nghỉ phép*: lọc theo trạng thái, Duyệt / Từ chối | FR-20 |
| D-12 | (Bản 2) Tab *Bảng lương*: tính theo tháng, tổng quỹ lương, xuất CSV | FR-21 |
| D-13 | (Bản 2) Tab *Ra vào (RFID)*: nhật ký quẹt thẻ tự làm mới 5 giây, tô đỏ lượt bị từ chối/cạy cửa | FR-24 |

## Use case tiêu biểu: chấm công tại kiosk
1. Bảo vệ mở app, bấm **Bật camera**.
2. Nhân viên đứng trước webcam.
3. App gửi ảnh lên `/api/recognize`, server trả kết quả.
4. App hiện "Nguyễn Văn An – VÀO 07:58 · Đúng giờ" nền xanh và thêm dòng vào nhật ký.
5. Nếu nhân viên đứng tiếp, lượt sau bị đánh dấu trùng (nền lam, "đã chấm lúc 07:58").

**Ngoại lệ:** không thấy mặt (cam), không nhận ra (đỏ), mất server (đỏ, kèm hướng dẫn chạy server).
