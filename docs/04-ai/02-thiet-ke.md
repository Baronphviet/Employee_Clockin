# Phần 4 – AI · 2. Tài liệu thiết kế

## 4A. Pipeline nhận diện
```mermaid
flowchart LR
  IMG[JPEG bytes] --> DEC[decode_image<br/>cv2.imdecode]
  DEC --> DET[YuNet FaceDetectorYN<br/>setInputSize theo ảnh<br/>score ≥ 0.8, NMS 0.3]
  DET -->|N×15| SEL[chọn mặt lớn nhất]
  SEL --> ALN[SFace.alignCrop<br/>112×112 theo 5 điểm mốc]
  ALN --> FEA[SFace.feature → 128-d]
  FEA --> NORM[chuẩn hoá L2]
  NORM --> MM["sims = M · v<br/>(M: ma trận mẫu đã chuẩn hoá)"]
  MM --> MAX[max theo từng nhân viên]
  MAX --> THR{≥ ngưỡng?}
  THR -->|có| OK[employee_id, score]
  THR -->|không| UNK[unknown]
```

## Lớp
```mermaid
classDiagram
  class FaceEngine { +detect(img) list~Detection~ ; +embed(img, det) ndarray ; +largest_face_embedding(img) }
  class FaceMatcher { +threshold ; +load(items) ; +match(vec) MatchResult ; +normalize(v)$ ; +size }
  class Detection { box ; score ; raw }
  class MatchResult { employee_id ; score ; accepted }
  FaceEngine --> Detection
  FaceMatcher --> MatchResult
```
- `FaceMatcher` **tách khỏi** `FaceEngine` và chỉ dùng numpy, nên kiểm thử được mà không cần model hay ảnh người thật.
- Ma trận mẫu được nạp lại (`load`) sau mỗi lần đăng ký, xoá mẫu hoặc sửa nhân viên. Nhân viên nghỉ (`active=0`) bị loại khỏi so khớp.
- Lưu vector dạng `float32` (512 byte/mẫu): 1 000 nhân viên × 5 mẫu ≈ 2,5 MB.

## Chọn ngưỡng
OpenCV Zoo công bố ngưỡng cosine 0,363 cho bài toán xác minh 1–1. Chấm công là 1–N: CSDL càng đông thì xác suất nhận nhầm càng cao, nên đặt mặc định **0,40**, thiên về "không nhận ra" (người dùng thử lại) hơn là chấm nhầm người. Có thể chỉnh bằng `FA_THRESHOLD`.

## 4B. Thiết kế Project AI
Nguyên tắc:
1. **Một điểm vào**: `AGENTS.md` ngắn gọn, đủ để AI/người mới chạy được dự án và không phá quy ước.
2. **Quyết định có lý do**: mỗi lựa chọn lớn là một ADR (bối cảnh → quyết định → hệ quả).
3. **Nhiệm vụ đo được**: mỗi task có mã, tiêu chí hoàn thành, file liên quan.
4. **Prompt có thể tái dùng**: prompt mẫu ghi rõ bối cảnh, ràng buộc và cách kiểm tra kết quả (lệnh test).
5. **Luôn đồng bộ với mã**: sửa kiến trúc thì cập nhật ADR/CONTEXT trong cùng commit (quy định trong CONVENTIONS).
