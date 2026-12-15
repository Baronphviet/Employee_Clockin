# 5.1. Quy trình kỹ nghệ ngược module `att_codec`

## Mục tiêu
Thầy yêu cầu: *sau khi có project, viết thêm một module để đưa vào hệ thống, bắt đầu từ mã máy, dịch ngược, rồi quay lại phân tích*. Nhóm chọn module **att_codec** vì nó là mắt xích dùng chung giữa phần cứng và phần mềm:

| Nơi dùng | Vai trò |
|---|---|
| Firmware ESP32-CAM | Đóng gói header 16 byte (magic, version, flags, device_id, timestamp, độ dài ảnh, CRC-16) gửi kèm mỗi ảnh JPEG |
| Server (Python, qua `ctypes`) | Kiểm tra header (chống gói hỏng/giả), phân loại chấm công (đúng giờ / muộn / về sớm) |
| Bộ giả lập ESP32 | Tạo gói tin giống hệt firmware |

## Sơ đồ quy trình (vòng lặp kỹ nghệ ngược)

```mermaid
flowchart LR
  A[Mã nguồn C<br/>src/att_codec.c] -->|1. gcc -O2, strip| B[Mã máy<br/>libattcodec.so / attcodec.dll]
  B -->|2. objdump, readelf, strings| C[Hợp ngữ x86-64<br/>build/03_*.asm]
  C -->|3. Phân tích từng khối lệnh| D[Mã tái tạo<br/>att_codec_recon.c<br/>attcodec_py.py]
  D -->|4. Kiểm thử vi sai<br/>62 880 + 9 000 ca| B
  D -->|5. Quay lại phân tích:<br/>phát hiện rủi ro| E[Cải tiến v1.1<br/>att_unpack_header_ex]
  E -->|6. Build lại, test lại| B
  B -->|7. Tích hợp| F[Server qua ctypes<br/>+ firmware ESP32]
```

## Các bước và lệnh
Tất cả nằm trong `reverse-engineering/build.sh` (chạy trên Linux/WSL/Git-Bash có gcc):

| Bước | Lệnh | Kết quả |
|---|---|---|
| 1. Biên dịch ra mã máy | `gcc -O2 -fPIC -shared` + `strip --strip-unneeded`; `x86_64-w64-mingw32-gcc` cho Windows | `build/libattcodec.so`, `build/attcodec.dll` |
| 2a. Bảng symbol export | `objdump -T` | `01_exported_symbols.txt` (địa chỉ + kích thước từng hàm) |
| 2b. Dịch ngược toàn bộ | `objdump -d -M intel` | `02_disassembly_full.asm` |
| 2c. Cắt từng hàm | `objdump --start-address --stop-address` | `03_<ten_ham>.asm` |
| 2d. Chuỗi, header ELF, hexdump | `strings`, `readelf -h`, `od` | `04_*`, `05_*`, `06_*` |
| 2e. Bản Windows | `x86_64-w64-mingw32-objdump -d` | `07_dll_disassembly_windows.asm` |
| 3. Tái tạo | viết tay từ asm | `reconstructed/att_codec_recon.c`, `server/app/attcodec_py.py` |
| 4. Kiểm thử vi sai | `tests/test_recon_c.c`, `tests/test_differential.py` | `08_differential_c.log`: 0 sai khác |

> Với firmware thật trên ESP32 (kiến trúc Xtensa LX6), quy trình y hệt: lấy file `.elf` từ thư mục build của Arduino/PlatformIO rồi dùng `xtensa-esp32-elf-objdump -d`. Có thể đọc trực tiếp từ chip bằng `esptool.py read_flash 0x10000 0x300000 app.bin`. Có thể mở thêm bằng **Ghidra** (mã nguồn mở của NSA) với processor *Xtensa:LE:32*.

## Công cụ (đều là mã nguồn mở)
GNU binutils (objdump, readelf, strings, strip), GCC, MinGW-w64, Python `ctypes`, pytest. Có thể dùng thêm Ghidra hoặc radare2 để xem đồ thị luồng điều khiển.
