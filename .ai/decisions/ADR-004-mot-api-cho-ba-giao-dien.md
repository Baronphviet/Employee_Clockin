# ADR-004: Một REST API dùng chung cho Desktop, App, Web
- **Quyết định:** Mọi nghiệp vụ (nhận diện, IN/OUT, phân loại, báo cáo) nằm ở server. Ba giao diện là client mỏng.
- **Hệ quả:** Sửa luật chấm công chỉ sửa một chỗ, có test. Desktop/App/Web chỉ test phần hiển thị (hàm thuần). Đổi lại, cả ba phụ thuộc server: Desktop báo rõ khi mất kết nối.
