# Phần 4 – AI · 4. Tài liệu kiểm thử

## Unit test (`server/tests/test_matcher.py`, `test_face_engine_real.py`)
| ID | Test | Mục tiêu | Kết quả |
|---|---|---|---|
| AI-U01 | `test_empty_matcher_rejects` | CSDL rỗng thì không nhận ai | Đạt |
| AI-U02 | `test_match_same_person_accepted` | Vector + nhiễu 10% vẫn nhận đúng, điểm > 0,9 | Đạt |
| AI-U03 | `test_unknown_person_rejected` | Vector ngẫu nhiên khác thì bị từ chối | Đạt |
| AI-U04 | `test_multiple_samples_per_employee_take_max` | Nhiều mẫu một người, lấy max | Đạt |
| AI-U05 | `test_normalize_zero_vector_safe` | Không chia cho 0 | Đạt |
| AI-U06 | `test_threshold_boundary` | Điểm = ngưỡng thì chấp nhận (≥) | Đạt |
| AI-U07 | `test_decode_image_invalid_returns_none` | Byte rác thì trả None, không crash | Đạt |
| AI-U08 | `test_image_quality_dark_and_small_face` | Ảnh tối, mặt 30 px bị đánh dấu không đạt | Đạt |
| AI-I01 | `test_no_face_on_blank_image` (model thật) | Ảnh trơn: YuNet không báo mặt giả | Đạt |
| AI-I02 | `test_missing_model_dir_raises` | Thiếu model thì báo lỗi rõ ràng | Đạt |

Các test API dùng `FakeEngine` (màu chủ đạo của ảnh đóng vai danh tính) để kiểm tra luồng end-to-end mà **không cần ảnh người thật**. Ảnh khuôn mặt là dữ liệu cá nhân, nên không đưa vào kho mã.

## Kiểm thử độ chính xác với người thật (thủ công, nên làm khi demo)
| ID | Kịch bản | Tiêu chí |
|---|---|---|
| AI-M01 | 5 người, mỗi người đăng ký 3 ảnh, mỗi người thử 10 lần | Nhận đúng ≥ 95% |
| AI-M02 | 3 người chưa đăng ký thử 10 lần | Nhận nhầm = 0 (FAR) |
| AI-M03 | Đeo khẩu trang | Ghi nhận tỉ lệ (dự kiến giảm mạnh, cần đăng ký thêm mẫu có khẩu trang) |
| AI-M04 | Đưa ảnh in hoặc ảnh điện thoại của người đã đăng ký | Ghi nhận: hệ thống **chưa** có chống giả mạo (liveness), đã đưa vào backlog TASK-AI-04 |
| AI-M05 | Đo thời gian `/api/recognize` | < 1 s |

Bảng ghi kết quả AI-M01..M05 để trống trong `docs/10-bao-cao-kiem-thu.md` cho nhóm điền khi demo.

## Kiểm thử Project AI
| ID | Cách kiểm | Tiêu chí |
|---|---|---|
| PA-01 | Đưa thư mục dự án cho một người (hoặc trợ lý AI) chưa biết gì, yêu cầu "chạy dự án và toàn bộ test" chỉ dựa trên `.ai/AGENTS.md` | Làm được trong ≤ 15 phút |
| PA-02 | Yêu cầu làm 1 task trong `TASKS.md` theo prompt mẫu | Code mới có test, không phá test cũ |
| PA-03 | Hỏi "vì sao dùng SQLite" | Trả lời được từ ADR-003 |
