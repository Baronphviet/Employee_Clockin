# Prompt mẫu: viết unit test cho mã có sẵn

```
Đọc <đường dẫn file>. Liệt kê các nhánh/điều kiện biên (đầu vào rỗng, None, ngưỡng =, lỗi mạng).
Viết test pytest (hoặc node:test cho JS) phủ từng nhánh, đặt trong thư mục tests cạnh mã.
Với mã cần camera/model/mạng: dùng FakeEngine (server/tests/conftest.py), client_factory giả (iot.py)
hoặc HTTPServer giả (desktop/tests/test_client.py).
Chạy test, báo số ca đạt và nhánh nào chưa phủ.
```
