# Phần 2 – App (di động) · 1. Tài liệu mô tả

## Mục đích
App cho **nhân viên** trên điện thoại: xem mình đã chấm công chưa, lịch sử và tổng hợp tháng, và **tự chấm công bằng camera trước** khi làm việc ngoài cổng (ví dụ ở công trường, hoặc khi thiết bị ở cửa hỏng).

App làm dạng **PWA (Progressive Web App)**: mở bằng trình duyệt rồi chọn "Thêm vào màn hình chính" là thành biểu tượng như app thật, chạy toàn màn hình, có cache giao diện. Không phải qua cửa hàng ứng dụng, và một mã nguồn chạy được cả Android lẫn iOS.

## Chức năng
| Mã | Chức năng | Yêu cầu |
|---|---|---|
| A-01 | Đăng nhập bằng mã nhân viên + mật khẩu, token 12 giờ (bản 2) | FR-12, FR-13 |
| A-07 | Xin nghỉ phép, xem số phép còn, huỷ đơn chờ (bản 2) | FR-19 |
| A-08 | Xem phiếu lương theo tháng (bản 2) | FR-21 |
| A-09 | Xem lịch ca 14 ngày, đổi mật khẩu, đặt PIN cửa (bản 2) | FR-17, FR-23 |
| A-02 | Thẻ "Hôm nay": giờ vào, giờ ra, nhãn Đúng giờ/Đi muộn kèm số phút | FR-10 |
| A-03 | Chấm công bằng khuôn mặt (camera trước, gửi ảnh mỗi 1,5 s, dừng khi nhận diện xong) | FR-05, FR-07, FR-12 |
| A-04 | Cảnh báo nếu khuôn mặt nhận ra **không phải** người đang đăng nhập (chống chấm hộ) | FR-12 |
| A-05 | Thống kê tháng: ngày công, lần muộn, về sớm | FR-10 |
| A-06 | Lịch sử 14 ngày, mỗi ngày một dòng (vào → ra, số giờ, nhãn) | FR-10 |
| A-07 | Cài lên màn hình chính, mở được giao diện khi mạng chập chờn (service worker) | NFR-06 |

## Giới hạn
- Trình duyệt điện thoại chỉ cho dùng camera trên **HTTPS** hoặc `localhost`. Khi demo trong LAN qua `http://192.168.x.x` thì vẫn xem được công nhưng không chụp được (xem cách bật HTTPS trong tài liệu triển khai).
- Bản 2 đã có mật khẩu + token (ADR-007). Chưa có OTP và chưa giới hạn số lần đăng nhập sai (TASK-HR-16).

## Hai phiên bản app
| | PWA (`mobile/`) | **App Android native** (`mobile_flutter/`) |
|---|---|---|
| Công nghệ | HTML/JS chạy trong trình duyệt | Flutter (Dart), biên dịch ra APK |
| Cài đặt | "Thêm vào màn hình chính" | Cài file `app-release.apk` |
| Camera | Cần HTTPS | Dùng trực tiếp, kể cả server HTTP trong LAN |
| Chức năng | A-01 → A-07 | A-01 → A-06 (giống nhau), cùng API |

Bản native đáp ứng yêu cầu "app điện thoại" đúng nghĩa; bản PWA giữ lại cho iPhone và máy không cài được APK.
