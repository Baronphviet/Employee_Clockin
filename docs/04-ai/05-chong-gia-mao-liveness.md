# Chống giả mạo khuôn mặt (Anti-Spoofing & Liveness Detection)

## 1. Mục tiêu
Khắc phục điểm yếu của hệ thống nhận diện khuôn mặt chỉ dựa trên 1 khung hình tĩnh (có thể bị giả mạo bằng ảnh in trên giấy hoặc ảnh hiển thị trên màn hình điện thoại).

## 2. Cơ chế 2 tầng trong `server/app/liveness.py`

### Tầng 1: Passive Anti-Spoofing & Định vị khung hình (`check_framing`, `analyze_passive`)
Áp dụng cho **mọi nguồn ảnh** (ESP32-CAM gửi ảnh đơn lẫn Webcam):
- **Kiểm tra khung hình (`check_framing`)**: dùng bounding box và kích thước ảnh để kiểm tra độ lệch tâm (`|dx|, |dy| <= 0.24`), tỷ lệ chiều cao khuôn mặt (`0.18 <= h/H <= 0.78`), không cắt sát mép, độ sáng `40 <= brightness <= 235`.
- **Phân tích thụ động (`analyze_passive`)** trên ROI khuôn mặt chuẩn hóa `96×96`:
  1. **Độ sắc nét (`Laplacian variance`)**: phát hiện ảnh in mờ hoặc bề mặt phẳng.
  2. **Phổ tần số cao 2D FFT (`hf_ratio`)**: phát hiện nhiễu lưới Moiré đặc trưng khi chụp lại màn hình.
  3. **Điểm lóa phản quang (`specular_ratio` trên HSV)**: phát hiện ánh sáng phản chiếu từ mặt kính điện thoại (`V > 240, S < 35`).
  4. **Độ phong phú sắc độ (`chroma_std` trên YCrCb)**: phát hiện ảnh in phẳng thiếu chiều sâu màu.

### Tầng 2: Active Challenge-Response (`ChallengeStore`, `verify_active_challenge`)
Áp dụng cho các client tương tác (**Web Kiosk**, **Mobile PWA**, **Desktop App**):
1. Client gọi `POST /api/liveness/challenge` để nhận `challenge_id` dùng 1 lần (hết hạn sau 20 giây) và thử thách ngẫu nhiên (`turn_left` hoặc `turn_right`).
2. Client hướng dẫn người dùng giữ mặt trong khung oval (`frame_front`), sau đó quay nhẹ đầu theo mũi tên chỉ dẫn (`frame_action`).
3. Server kiểm tra đồng thời 3 điều kiện:
   - **Chuyển động thực** giữa 2 khung hình (`mean_abs_diff >= 1.5`, chặn phát lại ảnh tĩnh).
   - **Cùng một người** (`cosine(vec_front, vec_action) >= 0.42`).
   - **Góc quay đầu 3D (`yaw_ratio`)** tính từ 5 điểm landmark của YuNet (`(nose_x - mid_eye_x) / eye_dist`) thay đổi đúng chiều thử thách (`|delta_yaw| >= 0.09`).

## 3. Kiểm thử
Xem unit test đầy đủ tại [`server/tests/test_liveness.py`](../../server/tests/test_liveness.py) và [`web/tests/kiosk_guide.test.js`](../../web/tests/kiosk_guide.test.js).
