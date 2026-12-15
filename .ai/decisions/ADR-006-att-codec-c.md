# ADR-006: Module att_codec viết bằng C, dùng chung firmware và server
- **Bối cảnh:** Header gói tin và luật phân loại cần **giống hệt** ở thiết bị và server. Đề tài yêu cầu một module để làm kỹ nghệ ngược từ mã máy.
- **Quyết định:** Viết C99 thuần; firmware biên dịch trực tiếp; server nạp `.so/.dll` bằng `ctypes`; có bản Python tái tạo từ dịch ngược làm fallback, được chứng minh tương đương bằng test vi sai.
- **Hệ quả:** Một nguồn sự thật cho giao thức. Đổi giao thức thì phải build lại + test vi sai (quy tắc 5 trong AGENTS.md).
