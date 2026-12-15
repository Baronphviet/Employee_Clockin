# 5.3. Quay lại phân tích: kiểm chứng, rủi ro, cải tiến, tích hợp

## 5.3.1. Kiểm chứng bản tái tạo bằng kiểm thử vi sai
Bản tái tạo chỉ được coi là đúng khi cho **kết quả giống hệt** mã máy trên rất nhiều đầu vào:

| Bộ test | Nội dung | Số ca | Kết quả |
|---|---|---|---|
| `tests/test_recon_c.c` (C) | CRC ngẫu nhiên 0–63 byte, pack, unpack có lật bit ngẫu nhiên, classify duyệt hết 1 440 phút × 2 chiều | 62 880 | 0 sai khác |
| `tests/test_differential.py` (Python) | CRC 2 000 mẫu, pack 1 000, unpack đột biến 1 000, `_ex` 17 độ dài, classify 3 cấu hình ca × 2 880 | ≈ 12 700 | đạt |

## 5.3.2. Rủi ro phát hiện khi phân tích
1. **Đọc tràn bộ đệm (quan trọng):** `att_unpack_header` không nhận tham số độ dài. Hợp ngữ luôn đọc `[rdi+0]` đến `[rdi+0xf]`. Nếu server hoặc thiết bị nhận gói ngắn hơn 16 byte rồi gọi thẳng hàm này, chương trình sẽ đọc ra ngoài vùng nhớ.
2. **Interposition qua PLT:** trong bản `.so`, `att_pack_header` và `att_unpack_header` gọi `att_crc16@plt` (vì `-fPIC` và symbol được export). Kẻ tấn công có quyền `LD_PRELOAD` có thể thay `att_crc16` để mọi CRC đều "đúng". Cách giảm thiểu: liên kết với `-Wl,-Bsymbolic`, hoặc để hàm export gọi một bản `static` nội bộ của CRC. Ghi nhận vào backlog (TASK-RE-03).
3. **CRC không phải chữ ký:** CRC-16 chỉ phát hiện lỗi truyền, không chống giả mạo. Ai biết định dạng gói (dựng lại được chỉ bằng `strings` + `objdump`) đều tạo được gói hợp lệ. Lớp bảo vệ thật là API key thiết bị. Hướng phát triển: HMAC-SHA256 với khoá riêng từng thiết bị (TASK-RE-04).
4. **Nghiệp vụ:** số phút muộn tính từ giờ vào ca, không trừ grace (xem 5.2.5). Phòng nhân sự cần xác nhận đây có phải quy định mong muốn không.

## 5.3.3. Cải tiến v1.1 (viết thêm module rồi đưa vào)
Từ rủi ro 1, nhóm **bổ sung hàm** `att_unpack_header_ex(in, len, ...)` trả về mã lỗi mới `ATT_ERR_LEN = -5` khi `len < 16`. Hợp ngữ của hàm mới xác nhận việc kiểm tra:
```asm
cmp rsi,0xf ; jbe -> mov eax,0xfffffffb (-5)
jmp att_unpack_header@plt            ; tail-call sang hàm cũ
```
Sau đó build lại, chạy lại toàn bộ kiểm thử vi sai (đạt), và cập nhật:
- `server/app/attcodec.py`: tự dùng `_ex` khi thư viện có hàm này.
- `server/app/attcodec_py.py`: bản tái tạo trả `-5` cho gói ngắn.
- Firmware: copy `att_codec.c/.h` v1.1 vào sketch.

## 5.3.4. Tích hợp vào hệ thống
```mermaid
sequenceDiagram
  participant CAM as ESP32-CAM (att_pack_header)
  participant API as Server /api/devices/{id}/frame
  participant LIB as libattcodec (ctypes)
  participant AI as YuNet + SFace
  CAM->>API: POST JPEG + X-FA-Packet (16 byte hex) + X-Api-Key
  API->>LIB: att_unpack_header_ex(packet, len)
  LIB-->>API: 0 / -2 / -3 / -4 / -5
  alt gói hỏng
    API-->>CAM: 400 BAD_CRC ... (LED đỏ)
  else hợp lệ và payload_len khớp
    API->>AI: nhận diện khuôn mặt
    API->>LIB: att_classify(phút, IN/OUT, ca)
    API-->>CAM: {"ok":true,"led":"green","name":...,"status":"LATE"}
  end
```
Endpoint `/api/health` trả về `"attcodec": "native"` khi server đang chạy bằng mã máy, hoặc `"python-reconstructed"` khi phải dùng bản tái tạo. Bản tái tạo đã được chứng minh tương đương, nên hệ thống vẫn chạy đúng trên máy không nạp được DLL.
