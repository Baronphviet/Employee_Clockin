/*
 * att_codec_recon.c - Mã C TÁI TẠO từ mã máy libattcodec.so (x86-64, gcc -O2, đã strip)
 *
 * Phương pháp: đọc build/03_*.asm (objdump -M intel), xác định quy ước gọi System V
 * (rdi, rsi, rdx, rcx, r8, r9 = tham số 1..6; eax = giá trị trả về), dịch từng khối lệnh
 * thành C, đặt lại tên biến theo ý nghĩa suy ra. Tên hàm có sẵn vì được export (.dynsym).
 * File này KHÔNG được viết từ mã nguồn gốc; dùng để so sánh ở bước "quay lại phân tích".
 */
#include <stdint.h>
#include <stddef.h>

/* @0x1140, 0x57 byte
 *   test rdi,rdi / test rsi,rsi ; je -> return 0xffff     => nếu data==NULL hoặc len==0
 *   mov eax,0xffffffff                                    => crc khởi tạo 0xFFFF (16 bit thấp)
 *   movzx edx,[rdi]; shl edx,8; xor eax,edx               => crc ^= byte << 8
 *   vòng trong edx=8: lea ecx,[rax+rax] (crc<<1); xor si,0x1021; test ax,ax; cmovs
 *        => nếu bit 15 (dấu của ax) = 1 thì crc = (crc<<1)^0x1021, ngược lại crc<<1
 *   => thuật toán CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, không reflect, xorout 0) */
uint16_t r_crc16(const uint8_t *data, size_t len) {
    uint32_t crc = 0xFFFFFFFF;
    if (data == NULL || len == 0) return 0xFFFF;
    const uint8_t *end = data + len;            /* lea r8,[rdi+rsi] */
    do {
        crc ^= (uint32_t)(*data) << 8;
        for (int i = 8; i != 0; i--) {
            uint32_t shifted = crc * 2;
            crc = ((int16_t)crc < 0) ? (shifted ^ 0x1021) : shifted;  /* cmovs, xor chỉ 16 bit thấp */
        }
        data++;
    } while (data != end);
    return (uint16_t)crc;
}

/* @0x11a0, 0xb7 byte
 *   test rdi,rdi; je -> return -1
 *   mov WORD [rbx],0x4146     => out[0..1] = 'F','A' (little-endian 0x4146)
 *   mov BYTE [rbx+2],1        => version 1
 *   chuỗi shl r8,8 / or ...; mov QWORD [rbx+3],r8 => compiler gộp ghi 8 byte out[3..10]:
 *        flags (r8b), device_id (si), ts (edx) byte 0..2 -> out[3..10]
 *   mov [rbx+0xb],ah; [rbx+0xc],dl; [rbx+0xd],al   => byte còn lại của ts/len
 *   mov esi,0xe; call att_crc16@plt; mov WORD [rbx+0xe],ax => crc(out,14) ghi vào out[14..15]
 *   mov eax,0x10              => return 16 */
int r_pack_header(uint8_t *out, uint16_t device_id, uint32_t ts, uint32_t payload_len, uint8_t flags) {
    if (out == NULL) return -1;
    out[0] = 0x46; out[1] = 0x41; out[2] = 1; out[3] = flags;
    out[4] = device_id & 0xFF; out[5] = device_id >> 8;
    for (int i = 0; i < 4; i++) out[6 + i] = (ts >> (8 * i)) & 0xFF;
    for (int i = 0; i < 4; i++) out[10 + i] = (payload_len >> (8 * i)) & 0xFF;
    uint16_t c = r_crc16(out, 14);
    out[14] = c & 0xFF; out[15] = c >> 8;
    return 16;
}

/* @0x1260, 0xbd byte
 *   test rdi,rdi -> -1 ; cmp WORD [rdi],0x4146 -> -2 ; cmp BYTE [rdi+2],1 -> -3
 *   movzx r15d,WORD [rdi+0xe]; call att_crc16(in,14); cmp ax,r15w -> -4
 *   sau đó mỗi con trỏ ra được kiểm tra NULL (test r12/r14/r13/rbp) trước khi ghi:
 *     flags<-[rbx+3] (byte), device_id<-[rbx+4] (word), ts<-[rbx+6] (dword), len<-[rbx+0xa] (dword)
 *   NHẬN XÉT: hàm không có tham số độ dài -> luôn đọc 16 byte (xem phân tích, mục rủi ro). */
int r_unpack_header(const uint8_t *in, uint16_t *device_id, uint32_t *ts, uint32_t *payload_len, uint8_t *flags) {
    if (in == NULL) return -1;
    if (*(const uint16_t *)in != 0x4146) return -2;
    if (in[2] != 1) return -3;
    uint16_t stored = *(const uint16_t *)(in + 14);
    if (r_crc16(in, 14) != stored) return -4;
    if (flags) *flags = in[3];
    if (device_id) *device_id = *(const uint16_t *)(in + 4);
    if (ts) *ts = *(const uint32_t *)(in + 6);
    if (payload_len) *payload_len = *(const uint32_t *)(in + 10);
    return 0;
}

/* @0x1360, 0x4e byte  (tham số: edi=minute, esi=is_checkin, edx=start, ecx=end, r8d=grace, r9=out)
 *   test esi,esi; je ra_ca
 *   vào ca: add r8d,edx (start+grace); cmp edi,r8d; jle -> status 0, off 0
 *           sub eax,edx (minute-start); status 1
 *   ra_ca : status 3; cmp edi,ecx; jge -> giữ 3, off 0
 *           sub ecx,edi (end-minute); status 2
 *   chung : test r9,r9; je bỏ qua; mov [r9],off; return status */
int r_classify(int minute, int is_checkin, int start, int end, int grace, int *minutes_off) {
    int status, off;
    if (is_checkin) {
        if (minute <= start + grace) { status = 0; off = 0; }
        else { status = 1; off = minute - start; }
    } else {
        if (minute >= end) { status = 3; off = 0; }
        else { status = 2; off = end - minute; }
    }
    if (minutes_off) *minutes_off = off;
    return status;
}
