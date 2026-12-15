# ADR-003: SQLite làm CSDL
- **Bối cảnh:** Quy mô vài chục đến vài trăm nhân viên; phải demo trên laptop, không có DBA.
- **Quyết định:** SQLite qua `sqlite3` chuẩn, một file, bật `foreign_keys`, khoá ghi bằng `threading.Lock`.
- **Hệ quả:** Không phải cài gì. Khi vượt ~50 lượt ghi/giây hoặc cần nhiều server thì chuyển sang PostgreSQL; tầng `Database` đã gom mọi câu SQL vào một lớp nên đổi dễ.
