# Phần 3 – Web · 4. Tài liệu kiểm thử

## Unit test JavaScript (`web/tests/utils.test.js`)
| ID | Test | Kết quả |
|---|---|---|
| WB-U01 | Nhãn trạng thái tiếng Việt + lớp màu | Đạt |
| WB-U02 | Định dạng giờ `HH:MM`, ngày `dd/mm/yyyy`, `isoDate` | Đạt |
| WB-U03 | `escapeHtml` chặn `<img onerror>`; `null` thành chuỗi rỗng | Đạt |
| WB-U04 | `validateEmployee`: mã có dấu cách, email, số điện thoại | Đạt |
| WB-U05 | `groupByDay` + `workHours` (08:20 → 17:05 = 8,8 giờ; ngày chưa ra) | Đạt |
| WB-U06 | `recognitionMessage`: null, không mặt, không nhận ra, đúng giờ, trùng | Đạt |

## Kiểm thử API mà Web sử dụng (pytest, `server/tests/test_api.py`)
| ID | Test | Kết quả |
|---|---|---|
| WB-A01 | `test_employee_crud_and_validation`: tạo, trùng mã 409, rỗng 422, sửa, tra theo mã, 404, xoá | Đạt |
| WB-A02 | `test_enroll_and_recognize`: đăng ký 2 người, nhận đúng người, lượt 2 bị trùng, có sự kiện IoT | Đạt |
| WB-A03 | `test_enroll_no_face_and_bad_image`: 422 / 400 | Đạt |
| WB-A04 | `test_unknown_face` | Đạt |
| WB-A05 | `test_manual_attendance_reports_and_csv`: muộn 25 phút, báo cáo ngày/tháng, CSV có BOM | Đạt |
| WB-A06 | `test_static_pages_served`: `/` chuyển hướng tới `/web/` | Đạt |

## Kiểm thử giao diện tự động (Playwright)
Mở `/web/` → chụp màn Tổng quan → bấm *Nhân viên*, *Chấm công*, *Thiết bị & IoT* → chụp từng màn. Ảnh lưu ở `docs/images/`. Kiểm tra không có lỗi JS và các bảng đều có dữ liệu.

## Kiểm thử thủ công
| ID | Bước | Mong đợi |
|---|---|---|
| WB-M01 | Thêm NV với tên `<b>x</b>` | Hiện nguyên văn, không in đậm (đã chống XSS) |
| WB-M02 | Khuôn mặt → chụp 3 ảnh | Thông báo "Đã đăng ký ảnh thứ 3", cột Ảnh mặt = 3 |
| WB-M03 | Chấm công thử → đứng trước webcam | Nền xanh, JSON có `score` ≥ 0,4 |
| WB-M04 | Xuất CSV → mở Excel | Đúng tiếng Việt, đúng cột |
| WB-M05 | Thu nhỏ cửa sổ dưới 800 px | Menu chuyển thành thanh ngang |
