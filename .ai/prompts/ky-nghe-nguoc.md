# Prompt mẫu: phân tích ngược một hàm mã máy

```
Đầu vào: reverse-engineering/build/03_<ham>.asm (x86-64, Intel syntax, gcc -O2, đã strip).
Không đọc src/. Hãy:
1. Xác định tham số theo System V (rdi, rsi, rdx, rcx, r8, r9) và giá trị trả về.
2. Chia khối cơ bản, vẽ luồng điều khiển, giải thích từng hằng số.
3. Viết lại bằng C vào reconstructed/ và bằng Python vào server/app/attcodec_py.py.
4. Thêm ca kiểm thử vi sai vào tests/test_recon_c.c và tests/test_differential.py.
5. Chạy bash reverse-engineering/build.sh: yêu cầu "0 sai khác".
6. Ghi rủi ro hoặc hành vi bất ngờ phát hiện được vào docs/05-ky-nghe-nguoc/03-quay-lai-phan-tich.md.
```
