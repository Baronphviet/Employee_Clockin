# Phần 4 – AI · 1. Tài liệu mô tả

Phần AI gồm hai mảng:

## 4A. AI nhận diện khuôn mặt (chạy trong hệ thống)
| Mã | Chức năng | Yêu cầu |
|---|---|---|
| AI-01 | Phát hiện khuôn mặt + 5 điểm mốc trong ảnh bất kỳ kích thước (YuNet) | FR-04 |
| AI-02 | Chọn khuôn mặt **lớn nhất**, tức người đứng gần thiết bị nhất | FR-04 |
| AI-03 | Căn chỉnh mặt theo điểm mốc, trích vector đặc trưng 128 chiều (SFace) | FR-04 |
| AI-04 | So khớp 1–N với toàn bộ mẫu trong CSDL bằng cosine; mỗi nhân viên có nhiều mẫu, lấy điểm cao nhất | FR-05 |
| AI-05 | Chấp nhận khi điểm ≥ ngưỡng (mặc định 0,40); dưới ngưỡng là "người lạ", gửi sự kiện `unknown_face` lên IoT | FR-05, FR-11 |
| AI-06 | Đánh giá chất lượng ảnh: độ sáng trung bình, kích thước mặt | FR-06 |
| AI-07 | Nạp model lười (lazy) khi cần lần đầu; báo 503 rõ ràng nếu thiếu file model | NFR-04 |

**Hiệu năng đo được** (ảnh 640×480, CPU 2 nhân, không GPU): phát hiện ≈ 11 ms, trích đặc trưng ≈ 11 ms, so khớp với 5 000 mẫu (1 000 người × 5) < 1 ms, tức ~25 ms mỗi lượt chấm công. Đáp ứng NFR-01 (≤ 1 s) với dư địa lớn.

## 4B. Project AI: quản lý, phát triển, triển khai đề tài
Thư mục **`.ai/`** ở gốc dự án là "bộ nhớ dự án" cho người tiếp quản, và cho trợ lý AI lập trình (Claude, Copilot, Codex, Gemini…). Thầy yêu cầu "để những người sau đọc lại làm tiếp", nên thư mục này trả lời các câu hỏi:

| Câu hỏi của người mới | File |
|---|---|
| Dự án là gì, chạy thế nào, quy tắc gì? (AI đọc đầu tiên) | `.ai/AGENTS.md` (và `CLAUDE.md` trỏ tới) |
| Kiến trúc, thuật ngữ, ai làm gì? | `.ai/PROJECT_CONTEXT.md` |
| Đang làm tới đâu, việc tiếp theo? | `.ai/TASKS.md` (backlog có mã, trạng thái, tiêu chí xong) |
| Lộ trình các phiên bản? | `.ai/ROADMAP.md` |
| Viết code theo chuẩn nào? | `.ai/CONVENTIONS.md` |
| Vì sao chọn X mà không chọn Y? | `.ai/decisions/ADR-00x-*.md` |
| Triển khai lên máy thật thế nào? | `.ai/DEPLOY.md` |
| Nhờ AI làm việc lặp lại (thêm API, viết test, dịch ngược…) | `.ai/prompts/*.md` (prompt mẫu đã kiểm chứng) |
| Bàn giao cuối kỳ | `.ai/HANDOVER.md` |
