# Phần 2 – App (di động) · 4. Tài liệu kiểm thử

## Unit test tự động (Node.js `node:test`)
Chạy: `node --test "web/tests/*.test.js" "mobile/tests/*.test.js"`

| ID | Test | Mục tiêu | Kết quả |
|---|---|---|---|
| AP-U01 | `normalizeCode` | Cắt khoảng trắng, viết hoa, chịu được `undefined` | Đạt |
| AP-U02 | `todayView khi chưa chấm công` | Hiện "Chưa chấm công" | Đạt |
| AP-U03 | `todayView lấy giờ vào sớm nhất và giờ ra muộn nhất` | Nhiều lượt ra: lấy 17:10 chứ không lấy 12:00; nhãn "Đi muộn 15" màu cam | Đạt |
| (dùng chung) | các test của `utils.js` (Phần Web) | `groupByDay`, `workHours`, `recognitionMessage` | Đạt |

## Kiểm thử giao diện tự động (Playwright, khung 390×844)
Đăng nhập `NV002` / `123456` → kiểm tra thẻ Hôm nay hiện `08:23` + "Đi muộn 23′", thống kê tháng có số, lịch sử có ≥ 1 dòng. Đã chạy khi phát triển; ảnh chụp lưu ở `docs/images/mobile.png`.

## Kiểm thử thủ công
| ID | Bước | Mong đợi |
|---|---|---|
| AP-M01 | Nhập mã không tồn tại | Thông báo đỏ "Không tìm thấy nhân viên" |
| AP-M02 | Đóng trình duyệt rồi mở lại | Tự vào thẳng trang chính (nhớ mã) |
| AP-M03 | Chấm công bằng mặt của chính mình | "Tên – Vào hh:mm (Đúng giờ)", camera tự tắt, thẻ Hôm nay cập nhật |
| AP-M04 | Đăng nhập NV A nhưng đưa mặt NV B | Cảnh báo "Khuôn mặt là B, không phải bạn – không ghi công."; server trả `not_you` (test HR-I10) |
| AP-M05 | Mở qua HTTP trong LAN trên điện thoại | Báo cần HTTPS, phần xem công vẫn chạy |
| AP-M06 | "Thêm vào màn hình chính" | Có biểu tượng FaceAttend, mở toàn màn hình |

## Kiểm thử app native (`flutter test`, chạy trong GitHub Actions)
| ID | Test | Nội dung |
|---|---|---|
| AN-U01..03 | `logic_test.dart` – định dạng | Nhãn, tông màu, ngày giờ, mã NV |
| AN-U04..05 | `normalizeServer` | Tự thêm `http://` và cổng 8000; https giữ nguyên; chuỗi rỗng trả về null |
| AN-U06..07 | `todayView` | Chưa chấm công; vào sớm nhất / ra muộn nhất, "Đi muộn 15 phút" |
| AN-U08 | `groupByDay + workHours` | Gộp ngày, 8,8 giờ |
| AN-U09..11 | `recognitionMessage` | Lỗi, không mặt, không nhận ra; **chống chấm hộ**; thành công / trùng |
| AN-U12..17 | `api_test.dart` | URL đúng, giải mã UTF-8, 404 → ApiException, mất mạng → status 0, tham số lọc, multipart có ảnh |

Ngoài ra, workflow chạy `flutter analyze` (lỗi phân tích làm hỏng build) và `flutter build apk`, coi như kiểm tra biên dịch.

| ID | Thủ công trên điện thoại | Mong đợi |
|---|---|---|
| AN-M01 | Cài APK, mở app, nhập IP + NV001 / 123456 | Vào Trang chủ, thấy lịch sử |
| AN-M02 | Bấm Chấm công, nhìn camera | "Vào hh:mm · Đúng giờ/Đi muộn", bấm Xong thì Trang chủ cập nhật |
| AN-M03 | Người khác nhìn camera | "Khuôn mặt là …, không phải bạn" |
| AN-M04 | Tắt server | Thông báo "Không kết nối được server" |
