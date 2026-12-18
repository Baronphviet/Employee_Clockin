/*
 * att_codec.h - Module mã hoá gói tin & luật chấm công dùng chung
 *               cho firmware ESP32-CAM và server (qua ctypes).
 *
 * Gói tin header 16 byte (little-endian) gửi kèm mỗi ảnh JPEG:
 *   off  size  field
 *   0    2     magic      = 0x4146 ('F','A')
 *   2    1     version    = 1
 *   3    1     flags      (bit0: motion, bit1: low-light, bit2: retry)
 *   4    2     device_id
 *   6    4     timestamp  (unix epoch, giây)
 *   10   4     payload_len (số byte ảnh JPEG)
 *   14   2     crc16      CRC-16/CCITT-FALSE của byte 0..13
 */
#ifndef ATT_CODEC_H
#define ATT_CODEC_H

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

#if defined(_WIN32)
#define ATT_API __declspec(dllexport)
#else
#define ATT_API __attribute__((visibility("default")))
#endif

#define ATT_HEADER_SIZE 16
#define ATT_MAGIC 0x4146u
#define ATT_VERSION 1u

/* Mã lỗi */
#define ATT_OK 0
#define ATT_ERR_NULL -1
#define ATT_ERR_MAGIC -2
#define ATT_ERR_VERSION -3
#define ATT_ERR_CRC -4
#define ATT_ERR_LEN -5  /* v1.1: bổ sung sau phân tích ngược */

/* Trạng thái chấm công */
#define ATT_ON_TIME 0
#define ATT_LATE 1
#define ATT_EARLY_LEAVE 2
#define ATT_NORMAL_OUT 3

ATT_API uint16_t att_crc16(const uint8_t *data, size_t len);

ATT_API int att_pack_header(uint8_t *out, uint16_t device_id, uint32_t ts,
                            uint32_t payload_len, uint8_t flags);

ATT_API int att_unpack_header(const uint8_t *in, uint16_t *device_id,
                              uint32_t *ts, uint32_t *payload_len,
                              uint8_t *flags);

/* v1.1 - Bổ sung sau khi dịch ngược phát hiện att_unpack_header không nhận độ dài
 * bộ đệm (đọc cố định 16 byte -> nguy cơ đọc tràn nếu gói tin ngắn).
 * Bản _ex kiểm tra len trước khi giải mã. */
ATT_API int att_unpack_header_ex(const uint8_t *in, size_t len, uint16_t *device_id,
                                 uint32_t *ts, uint32_t *payload_len, uint8_t *flags);

/* minute_of_day: 0..1439 (giờ*60+phút) theo giờ địa phương.
 * is_checkin = 1 -> so với giờ vào ca (shift_start + grace)
 * is_checkin = 0 -> so với giờ tan ca (shift_end)
 * Trả về trạng thái; *minutes_off = số phút đi muộn / về sớm (>=0). */
ATT_API int att_classify(int minute_of_day, int is_checkin, int shift_start,
                         int shift_end, int grace, int *minutes_off);

#ifdef __cplusplus
}
#endif
#endif
