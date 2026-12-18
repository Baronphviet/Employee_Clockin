/* att_codec.c - xem mô tả trong att_codec.h */
#include "att_codec.h"

static void put_u16(uint8_t *p, uint16_t v) {
    p[0] = (uint8_t)(v & 0xFF);
    p[1] = (uint8_t)(v >> 8);
}

static void put_u32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t)(v & 0xFF);
    p[1] = (uint8_t)((v >> 8) & 0xFF);
    p[2] = (uint8_t)((v >> 16) & 0xFF);
    p[3] = (uint8_t)(v >> 24);
}

static uint16_t get_u16(const uint8_t *p) {
    return (uint16_t)(p[0] | (p[1] << 8));
}

static uint32_t get_u32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) |
           ((uint32_t)p[3] << 24);
}

uint16_t att_crc16(const uint8_t *data, size_t len) {
    uint16_t crc = 0xFFFF;
    if (!data) return crc;
    for (size_t i = 0; i < len; i++) {
        crc ^= (uint16_t)data[i] << 8;
        for (int b = 0; b < 8; b++) {
            if (crc & 0x8000)
                crc = (uint16_t)((crc << 1) ^ 0x1021);
            else
                crc = (uint16_t)(crc << 1);
        }
    }
    return crc;
}

int att_pack_header(uint8_t *out, uint16_t device_id, uint32_t ts,
                    uint32_t payload_len, uint8_t flags) {
    if (!out) return ATT_ERR_NULL;
    put_u16(out + 0, ATT_MAGIC);
    out[2] = ATT_VERSION;
    out[3] = flags;
    put_u16(out + 4, device_id);
    put_u32(out + 6, ts);
    put_u32(out + 10, payload_len);
    put_u16(out + 14, att_crc16(out, 14));
    return ATT_HEADER_SIZE;
}

int att_unpack_header(const uint8_t *in, uint16_t *device_id, uint32_t *ts,
                      uint32_t *payload_len, uint8_t *flags) {
    if (!in) return ATT_ERR_NULL;
    if (get_u16(in) != ATT_MAGIC) return ATT_ERR_MAGIC;
    if (in[2] != ATT_VERSION) return ATT_ERR_VERSION;
    if (get_u16(in + 14) != att_crc16(in, 14)) return ATT_ERR_CRC;
    if (flags) *flags = in[3];
    if (device_id) *device_id = get_u16(in + 4);
    if (ts) *ts = get_u32(in + 6);
    if (payload_len) *payload_len = get_u32(in + 10);
    return ATT_OK;
}

int att_unpack_header_ex(const uint8_t *in, size_t len, uint16_t *device_id,
                         uint32_t *ts, uint32_t *payload_len, uint8_t *flags) {
    if (!in) return ATT_ERR_NULL;
    if (len < ATT_HEADER_SIZE) return ATT_ERR_LEN;
    return att_unpack_header(in, device_id, ts, payload_len, flags);
}

int att_classify(int minute_of_day, int is_checkin, int shift_start,
                 int shift_end, int grace, int *minutes_off) {
    int off = 0, status;
    if (is_checkin) {
        int limit = shift_start + grace;
        if (minute_of_day > limit) {
            off = minute_of_day - shift_start;
            status = ATT_LATE;
        } else {
            status = ATT_ON_TIME;
        }
    } else {
        if (minute_of_day < shift_end) {
            off = shift_end - minute_of_day;
            status = ATT_EARLY_LEAVE;
        } else {
            status = ATT_NORMAL_OUT;
        }
    }
    if (minutes_off) *minutes_off = off;
    return status;
}
