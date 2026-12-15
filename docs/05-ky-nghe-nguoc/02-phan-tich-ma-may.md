# 5.2. Phân tích mã máy (dịch ngược)

Đầu vào duy nhất: file nhị phân `libattcodec.so` đã **strip** (không còn thông tin debug, không có tên biến). Mọi kết luận dưới đây rút ra từ hợp ngữ trong `reverse-engineering/build/`.

## 5.2.1. Thông tin tổng quát
- `readelf -h`: ELF64, little-endian, x86-64, kiểu DYN (thư viện chia sẻ).
- `objdump -T`: 5 hàm được export (vẫn còn tên vì là symbol động):

| Hàm | Địa chỉ | Kích thước |
|---|---|---|
| `att_crc16` | 0x1140 | 0x57 (87 byte) |
| `att_pack_header` | 0x11a0 | 0xb7 |
| `att_unpack_header` | 0x1260 | 0xbd |
| `att_unpack_header_ex` | 0x1320 | 0x34 (thêm ở v1.1) |
| `att_classify` | 0x1360 | 0x4e |

- `strings` lộ ra chuỗi `?FAu{`: đó là byte của lệnh `cmp WORD PTR [rdi],0x4146` + `jne`. Như vậy chỉ cần `strings` đã đoán được **magic "FA"** của giao thức.
- Quy ước gọi System V AMD64: tham số theo thứ tự `rdi, rsi, rdx, rcx, r8, r9`, giá trị trả về ở `eax`.

## 5.2.2. `att_crc16(data, len)`
```asm
test rdi,rdi ; je ret_ffff        ; data == NULL
test rsi,rsi ; je ret_ffff        ; len == 0
lea  r8,[rdi+rsi*1]               ; end = data + len
mov  eax,0xffffffff               ; crc = 0xFFFF (lấy 16 bit thấp)
L1: movzx edx,BYTE PTR [rdi] ; shl edx,8 ; xor eax,edx   ; crc ^= *p << 8
    mov edx,8                                           ; 8 vòng / byte
L2: lea ecx,[rax+rax*1]          ; t = crc << 1
    mov esi,ecx ; xor si,0x1021  ; t2 = t ^ 0x1021
    test ax,ax  ; mov eax,ecx ; cmovs eax,esi           ; nếu bit15 = 1 -> crc = t2
    sub edx,1 ; jne L2
    add rdi,1 ; cmp r8,rdi ; jne L1
```
**Kết luận:** đa thức `0x1021`, khởi tạo `0xFFFF`, dịch trái, không đảo bit → **CRC-16/CCITT-FALSE**. Kiểm chứng: CRC của chuỗi `"123456789"` = `0x29B1`, đúng giá trị kiểm tra chuẩn của thuật toán này.
Điểm thú vị: trình biên dịch thay `if` bằng lệnh **`cmovs`** (không rẽ nhánh), lấy cờ dấu của `ax` để biết bit 15.

## 5.2.3. `att_pack_header(out, device_id, ts, payload_len, flags)`
- `mov WORD PTR [rbx],0x4146` → 2 byte đầu = `46 41` = "FA".
- `mov BYTE PTR [rbx+0x2],0x1` → version = 1.
- Một chuỗi `shl r8,8 / or` rồi **`mov QWORD PTR [rbx+0x3],r8`**: GCC gộp 8 lần ghi byte (flags, device_id, 3 byte đầu của ts) thành một lần ghi 8 byte. Đây là tối ưu *store merging* của -O2, khiến hợp ngữ khó đọc hơn mã gốc.
- `mov esi,0xe ; call att_crc16@plt ; mov WORD PTR [rbx+0xe],ax` → CRC tính trên 14 byte đầu, ghi vào byte 14–15.
- Trả về `0x10` = 16.

Từ đó dựng lại được **định dạng gói tin**:

| Byte | 0–1 | 2 | 3 | 4–5 | 6–9 | 10–13 | 14–15 |
|---|---|---|---|---|---|---|---|
| Trường | magic 0x4146 | version | flags | device_id | timestamp | độ dài ảnh | CRC-16 |

## 5.2.4. `att_unpack_header(in, &dev, &ts, &len, &flags)`
Thứ tự kiểm tra suy ra từ các nhánh:
1. `test rdi,rdi` → trả `-1` (0xffffffff) nếu NULL
2. `cmp WORD [rdi],0x4146` → `-2` (sai magic)
3. `cmp BYTE [rdi+2],1` → `-3` (sai version)
4. `call att_crc16(in,14)` so với `WORD [rdi+0xe]` → `-4` (sai CRC)
5. Với mỗi con trỏ đầu ra (`r12, r14, r13, rbp`): `test reg,reg ; je` → chỉ ghi khi khác NULL.

Các trường được đọc bằng **một lệnh** (`movzx eax, WORD [rbx+4]`, `mov eax, DWORD [rbx+6]`). Trình biên dịch biết x86 là little-endian và cho phép đọc không thẳng hàng, nên đã thay hàm ghép byte bằng một lệnh nạp duy nhất.

## 5.2.5. `att_classify(minute, is_checkin, start, end, grace, *off)`
```asm
mov eax,edi ; test esi,esi ; je RA_CA
add r8d,edx ; cmp edi,r8d ; jle DUNG_GIO      ; minute <= start + grace
sub eax,edx ; mov edx,1 ; mov esi,eax         ; LATE, off = minute - start
GHI: test r9,r9 ; je +3 ; mov [r9],esi ; mov eax,edx ; ret
RA_CA: mov edx,3 ; cmp edi,ecx ; jge GHI      ; minute >= end -> NORMAL_OUT
       sub ecx,edi ; mov edx,2 ; mov esi,ecx   ; EARLY_LEAVE, off = end - minute
DUNG_GIO: xor edx,edx ; xor esi,esi ; jmp GHI  ; ON_TIME, off = 0
```
Bảng quyết định dựng lại:

| is_checkin | Điều kiện | Mã trả về | Số phút |
|---|---|---|---|
| 1 | minute ≤ start+grace | 0 = ON_TIME | 0 |
| 1 | minute > start+grace | 1 = LATE | minute − start (tính từ giờ vào ca, không trừ grace) |
| 0 | minute < end | 2 = EARLY_LEAVE | end − minute |
| 0 | minute ≥ end | 3 = NORMAL_OUT | 0 |

Phát hiện nghiệp vụ: số phút muộn được tính **từ giờ vào ca**, không trừ thời gian ân hạn. Ví dụ đến 08:25 với grace 10 phút thì bị ghi muộn 25 phút, không phải 15. Thông tin này đã được ghi vào đặc tả (FR-07).

## 5.2.6. Đối chiếu bản Windows (`attcodec.dll`)
`07_dll_disassembly_windows.asm` dùng quy ước gọi Microsoft x64: tham số ở `rcx, rdx, r8, r9`, tham số thứ 5 và 6 nằm trên stack, nên mã khác về thanh ghi. Logic và hằng số vẫn giống nhau (0x4146, 0x1021, 0xe, 0x10). Bản DLL gọi thẳng `att_crc16`, không qua PLT.
