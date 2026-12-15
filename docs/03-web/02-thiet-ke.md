# Phần 3 – Web · 2. Tài liệu thiết kế

## Công nghệ và lý do
HTML + CSS + **JavaScript thuần** (không framework, không bước build). Server phục vụ thư mục `web/` trực tiếp. Người làm tiếp chỉ cần sửa file rồi tải lại trang. Thiết bị nhúng/edge cũng không phải cài Node.

## Cấu trúc
| File | Vai trò |
|---|---|
| `web/index.html` | Khung trang: thanh bên + 6 `section` (mỗi màn hình một section), 2 `dialog` (nhân viên, khuôn mặt) |
| `web/css/style.css` | Hệ màu xanh rêu #0f6e56, thẻ, bảng, badge trạng thái; responsive dưới 800 px |
| `web/js/utils.js` | **Hàm thuần**, dạng UMD: chạy được cả trình duyệt lẫn Node để unit test |
| `web/js/app.js` | Điều hướng, gọi API (`api()`), dựng bảng, webcam |

## Mô hình điều hướng
`loaders[view]` là bảng tra: bấm menu thì ẩn mọi section, hiện section tương ứng và gọi loader để tải dữ liệu mới. Rời màn hình *Chấm công thử* thì camera tự tắt (`stopKiosk`).

## Bảo mật phía client
- Mọi dữ liệu từ server đi qua `escapeHtml` trước khi chèn vào `innerHTML` (chống XSS khi tên nhân viên chứa thẻ HTML). Có unit test cho việc này.
- Kiểm tra form (`validateEmployee`) ở client để phản hồi nhanh; server vẫn kiểm tra lại (mã trùng 409, rỗng 422).

## Gộp dữ liệu bảng công (`groupByDay`)
Đầu vào là danh sách lượt chấm. Khoá gộp là `day|employee_id`; giờ vào lấy lượt IN sớm nhất, giờ ra lấy lượt OUT muộn nhất. Kết quả sắp xếp ngày giảm dần, cùng ngày thì theo tên. `workHours` làm tròn tới 0,1 giờ.
