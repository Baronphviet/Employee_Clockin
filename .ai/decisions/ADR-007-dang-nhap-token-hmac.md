# ADR-007: Đăng nhập bằng token HMAC tự viết, phân quyền 3 vai trò

- Trạng thái: Chấp nhận (13/12/2026, bản 2)
- Bối cảnh: Bản 1 không có đăng nhập; ai biết mã nhân viên là xem được công của người đó. Thêm lương và ra vào cửa thì bắt buộc phải phân quyền.

## Quyết định
- Mật khẩu băm PBKDF2-HMAC-SHA256 (thư viện chuẩn `hashlib`), token dạng `uid.exp.HMAC` hết hạn sau 12 giờ, gửi qua `Authorization: Bearer`.
- 3 vai trò ADMIN / MANAGER / EMPLOYEE; phạm vi dữ liệu kiểm tra tập trung ở `AuthService.can_see_employee`.
- Thiết bị (ESP32-CAM, trạm RFID) vẫn dùng API key, không dùng tài khoản người.

## Phương án đã cân nhắc
| Phương án | Lý do không chọn |
|---|---|
| JWT (PyJWT) | Thêm thư viện; token của ta cũng chỉ là payload + chữ ký, đủ dùng |
| Session cookie | Không hợp với App Android và Desktop (không có trình duyệt) |
| OAuth2/OIDC (Keycloak) | Quá nặng cho đề tài chạy trong LAN; ghi thành TASK-HR-15 |

## Hệ quả
- Không cần bảng session; đổi `FA_SECRET` là thu hồi mọi token.
- Không thu hồi được một token riêng lẻ trước hạn; không có refresh token (người dùng đăng nhập lại sau 12 giờ).
- Mọi client cũ (bản 1) gọi API quản trị sẽ nhận 401, nên Web/PWA/Desktop/App đều được cập nhật cùng lúc.
