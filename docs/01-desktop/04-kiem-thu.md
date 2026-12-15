# Phần 1 – Desktop · 4. Tài liệu kiểm thử

## Unit test tự động (`desktop/tests`, pytest)
Chạy: `python -m pytest desktop/tests -v`

| ID | Test | Mục tiêu | Kết quả |
|---|---|---|---|
| DT-U01 | `test_throttle_interval_and_busy` | Không gửi khi đang bận; đủ 1,5 s mới gửi tiếp (dùng đồng hồ giả) | Đạt |
| DT-U02 | `test_format_result_cases` | 6 trường hợp hiển thị: lỗi mạng, không mặt, không nhận ra, muộn có số phút, trùng | Đạt |
| DT-U03 | `test_employee_row` | Chuyển dict thành dòng bảng, trạng thái "Nghỉ" | Đạt |
| DT-U04 | `test_validate_employee` | Thiếu mã/tên, email sai | Đạt |
| DT-U05 | `test_scale_to_fit` | Giữ tỉ lệ ảnh; kích thước 0 không gây lỗi | Đạt |
| DT-U06 | `test_health_and_list` | Gọi GET đúng URL + query (server HTTP giả lập) | Đạt |
| DT-U07 | `test_create_sends_json` | POST có Content-Type JSON | Đạt |
| DT-U08 | `test_recognize_multipart_and_params` | Multipart chứa đúng byte ảnh, tham số `record=false` | Đạt |
| DT-U09 | `test_http_error_detail` | Lỗi 422 chuyển thành `ApiError` kèm thông điệp tiếng Việt | Đạt |
| DT-U10 | `test_csv_text_and_connection_error` | Nhận CSV dạng text; server tắt thì `status = 0` | Đạt |
| DT-U11 | `test_encode_multipart` | Định dạng boundary đúng RFC 7578 | Đạt |

## Kiểm thử thủ công (giao diện, webcam)
| ID | Bước | Kết quả mong đợi |
|---|---|---|
| DT-M01 | Mở app khi server tắt | Thanh trạng thái báo mất kết nối, app không treo |
| DT-M02 | Thêm NV thiếu tên | Hộp cảnh báo "name: Bắt buộc" |
| DT-M03 | Chọn NV → *Đăng ký khuôn mặt* 3 lần, đổi góc mặt | Cột "Ảnh mặt" tăng lên 3, báo độ sáng |
| DT-M04 | Đăng ký trong phòng tối | Cảnh báo "Chất lượng thấp" |
| DT-M05 | Tab Kiosk → bật camera → đứng trước webcam | Nền xanh, "Tên – VÀO hh:mm · Đúng giờ/Đi muộn" |
| DT-M06 | Đứng tiếp 10 giây | Nền lam "đã chấm lúc…", nhật ký không thêm dòng |
| DT-M07 | Người chưa đăng ký đứng trước camera | Nền đỏ "Không nhận ra – điểm 0.xx" |
| DT-M08 | Tab Bảng chấm công → Xuất CSV → mở bằng Excel | Tiếng Việt hiển thị đúng |
