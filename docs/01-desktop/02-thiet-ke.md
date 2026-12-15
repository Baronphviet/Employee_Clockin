# Phần 1 – Desktop · 2. Tài liệu thiết kế

## Công nghệ
Python 3.10+, **Tkinter/ttk** (có sẵn trong Python Windows, không phải cài thêm), **OpenCV** đọc webcam (DirectShow trên Windows), **Pillow** hiển thị ảnh, `urllib` gọi API (không thêm thư viện HTTP).

## Kiến trúc: tách tầng để test được
```mermaid
classDiagram
  class App {
    +Notebook: Kiosk, Nhân viên, Bảng công, Báo cáo
    -_tick() 25 fps
    -run_bg(fn, on_ok, on_err)
  }
  class Camera {
    +start() bool
    +frame() ndarray
    +jpeg(q) bytes
    +stop()
    -_loop() luồng nền
  }
  class ApiClient {
    +health() list_employees() create_employee()
    +update_employee() delete_employee()
    +enroll_face(id,jpeg) recognize(jpeg)
    +attendance() daily() monthly() export_csv()
  }
  class logic {
    <<module thuần>>
    Throttle
    format_result()
    validate_employee()
    employee_row()
    scale_to_fit()
  }
  App --> Camera
  App --> ApiClient
  App --> logic
  ApiClient ..> Server : HTTP JSON / multipart
```
| File | Trách nhiệm | Test |
|---|---|---|
| `faceattend_desktop/app.py` | Giao diện, sự kiện | kiểm thử thủ công (mục 4) |
| `camera.py` | Đọc webcam trong luồng riêng, khoá `Lock` | thủ công |
| `client.py` | Gọi REST, mã hoá multipart, chuẩn hoá lỗi thành `ApiError(status, detail)` | `tests/test_client.py` |
| `logic.py` | Luật hiển thị, giới hạn tần suất, kiểm tra form | `tests/test_logic.py` |

## Thiết kế luồng (không treo giao diện)
- Mọi lời gọi mạng đi qua `run_bg`: chạy trong `threading.Thread`, trả kết quả về luồng giao diện bằng `root.after(0, …)`. Tkinter không an toàn đa luồng nên chỉ luồng chính được chạm vào widget.
- `Throttle(1.5s)` bảo đảm tại một thời điểm chỉ có một request nhận diện đang chạy, và các request cách nhau tối thiểu 1,5 s. Nhờ vậy server không bị dội ảnh khi mạng chậm.
- Webcam đọc liên tục ở luồng nền; luồng giao diện lấy khung mới nhất mỗi 40 ms (~25 fps).

## Giao diện
Thanh tiêu đề xanh (#0f6e56) hiển thị trạng thái server, và 4 tab:
- **Kiosk**: video bên trái, ô kết quả lớn đổi màu theo tông bên phải, danh sách nhật ký bên dưới.
- **Nhân viên**: Treeview bên trái, form bên phải, các nút *Đăng ký khuôn mặt (chụp webcam)* và *Đăng ký từ file ảnh…*.
- **Bảng chấm công**: bộ lọc ngày, combobox nhân viên, nút *Xuất CSV…*; dòng muộn hoặc về sớm tô màu cam.
- **Báo cáo tháng**: ô nhập YYYY-MM, bảng tổng hợp.
