# Phần 4 – AI · 3. Tài liệu triển khai

## Model
Hai file ONNX nằm ở `server/models/` (đã kèm sẵn trong gói dự án):
| File | Nguồn | Dung lượng | Giấy phép |
|---|---|---|---|
| `face_detection_yunet_2023mar.onnx` | github.com/opencv/opencv_zoo/models/face_detection_yunet | 227 KB | MIT |
| `face_recognition_sface_2021dec.onnx` | github.com/opencv/opencv_zoo/models/face_recognition_sface | 37 MB | Apache-2.0 |

Nếu thiếu, chạy `python scripts/download_models.py` (tải qua Git LFS media của GitHub).

## Thư viện
`opencv-python>=4.8` (có sẵn `FaceDetectorYN`, `FaceRecognizerSF`), `numpy`. Không cần GPU, không cần biên dịch.

## Quy trình đăng ký khuôn mặt khuyến nghị
1. Ánh sáng đều phía trước mặt; tránh ngược sáng.
2. 3–5 ảnh/người: nhìn thẳng, hơi nghiêng trái, hơi nghiêng phải, (có kính / không kính nếu có đeo).
3. Kiểm tra `quality.ok = true` trong phản hồi; mặt ≥ 60 px.
4. Dùng **Chấm công thử** trên Web để xem `score`: người đúng thường đạt 0,55–0,85.

## Dùng Project AI
- Người mới: đọc `.ai/AGENTS.md` → `PROJECT_CONTEXT.md` → `TASKS.md`.
- Với trợ lý AI lập trình: mở thư mục dự án, AI tự đọc `AGENTS.md`/`CLAUDE.md`. Giao việc bằng prompt mẫu trong `.ai/prompts/`, ví dụ: *"Làm TASK-WEB-03 theo .ai/prompts/them-chuc-nang.md"*.
- Kết thúc mỗi buổi: cập nhật trạng thái trong `TASKS.md`; thêm ADR nếu có quyết định mới.
