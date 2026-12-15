# Quy ước

## Mã nguồn
- Python 3.10+, kiểu dữ liệu có type hint, `from __future__ import annotations`. Dài dòng tối đa 120 ký tự.
- Tên hàm/biến tiếng Anh `snake_case`; docstring và comment **tiếng Việt**.
- JS: ES2020, không framework, không build; hàm thuần đặt ở `utils.js` (UMD) để Node test được.
- C (att_codec): C99, không cấp phát động, không phụ thuộc thư viện ngoài, little-endian tường minh.
- Không bắt lỗi chung chung trừ ở ranh giới hệ thống (mạng, camera), và luôn ghi lại thông điệp lỗi.

## API
- Tiền tố `/api/`; JSON; lỗi dạng `{"detail": "thông điệp tiếng Việt"}`.
- 201 khi tạo, 404 không thấy, 409 trùng, 422 dữ liệu sai, 401 sai key, 503 AI chưa sẵn sàng.

## Kiểm thử
- Tên file `test_*.py` / `*.test.js`. Mỗi bug sửa xong phải có test tái hiện bug đó.
- Không dùng ảnh người thật trong test; dùng `FakeEngine` hoặc vector ngẫu nhiên có seed.

## Git
- Nhánh `main` luôn chạy được. Làm việc trên nhánh `feat/<task-id>`.
- Commit: `<loại>(<phần>): <mô tả>`; loại ∈ feat, fix, test, docs, refactor, re (reverse-eng). Ví dụ `feat(web): xuất CSV theo phòng ban [TASK-WEB-03]`.
- Thay đổi kiến trúc thì cập nhật ADR + PROJECT_CONTEXT trong **cùng** commit.
