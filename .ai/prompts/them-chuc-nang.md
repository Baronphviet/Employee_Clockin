# Prompt mẫu: thêm một chức năng theo task

```
Bối cảnh: đọc .ai/AGENTS.md và .ai/PROJECT_CONTEXT.md.
Nhiệm vụ: thực hiện <TASK-ID> trong .ai/TASKS.md.
Ràng buộc:
- Nghiệp vụ đặt ở server/app; giao diện chỉ gọi API.
- Viết unit test trước hoặc cùng lúc; không dùng ảnh người thật.
- Giữ giao diện/tài liệu tiếng Việt, theo .ai/CONVENTIONS.md.
Hoàn thành khi:
- `python -m pytest` và `node --test "web/tests/*.test.js" "mobile/tests/*.test.js"` đều xanh.
- Cập nhật tài liệu phần tương ứng trong docs/ (mô tả/thiết kế/kiểm thử) và trạng thái task.
Trả lời: danh sách file đã sửa + kết quả test.
```
