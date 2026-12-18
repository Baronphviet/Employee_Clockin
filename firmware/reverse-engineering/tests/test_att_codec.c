/* Unit test C cho att_codec (chạy trên PC, cùng mã nguồn với firmware) */
#include <stdio.h>
#include <string.h>
#include "../src/att_codec.h"

static int fails = 0, total = 0;
#define CHECK(cond, msg)                                   \
    do {                                                   \
        total++;                                           \
        if (!(cond)) { fails++; printf("FAIL: %s\n", msg); } \
        else printf("PASS: %s\n", msg);                    \
    } while (0)

int main(void) {
    /* Vector chuẩn CRC-16/CCITT-FALSE: "123456789" -> 0x29B1 */
    CHECK(att_crc16((const uint8_t *)"123456789", 9) == 0x29B1, "crc16 check value 0x29B1");
    CHECK(att_crc16(NULL, 5) == 0xFFFF, "crc16 NULL -> init 0xFFFF");

    uint8_t h[16];
    CHECK(att_pack_header(h, 7, 1765500000u, 12345, 0x03) == 16, "pack tra ve 16");
    CHECK(h[0] == 0x46 && h[1] == 0x41, "magic little-endian 'FA'");

    uint16_t dev; uint32_t ts, len; uint8_t fl;
    CHECK(att_unpack_header(h, &dev, &ts, &len, &fl) == ATT_OK, "unpack OK");
    CHECK(dev == 7 && ts == 1765500000u && len == 12345 && fl == 3, "round-trip dung gia tri");

    h[8] ^= 0x01;
    CHECK(att_unpack_header(h, &dev, &ts, &len, &fl) == ATT_ERR_CRC, "phat hien sai CRC");
    h[8] ^= 0x01; h[0] = 0;
    CHECK(att_unpack_header(h, &dev, &ts, &len, &fl) == ATT_ERR_MAGIC, "phat hien sai magic");
    CHECK(att_pack_header(NULL, 1, 1, 1, 0) == ATT_ERR_NULL, "pack NULL");

    CHECK(att_unpack_header_ex(h, 10, &dev, &ts, &len, &fl) == ATT_ERR_LEN, "v1.1: tu choi goi ngan");
    h[0] = 0x46;
    CHECK(att_unpack_header_ex(h, 16, &dev, &ts, &len, &fl) == ATT_OK, "v1.1: goi du 16 byte OK");

    int off;
    CHECK(att_classify(8 * 60 + 5, 1, 480, 1020, 10, &off) == ATT_ON_TIME && off == 0, "vao 08:05 dung gio (grace 10)");
    CHECK(att_classify(8 * 60 + 10, 1, 480, 1020, 10, &off) == ATT_ON_TIME, "vao 08:10 bien grace");
    CHECK(att_classify(8 * 60 + 25, 1, 480, 1020, 10, &off) == ATT_LATE && off == 25, "vao 08:25 muon 25 phut");
    CHECK(att_classify(16 * 60 + 30, 0, 480, 1020, 10, &off) == ATT_EARLY_LEAVE && off == 30, "ra 16:30 ve som 30");
    CHECK(att_classify(17 * 60 + 2, 0, 480, 1020, 10, &off) == ATT_NORMAL_OUT && off == 0, "ra 17:02 binh thuong");

    printf("\n%d/%d test passed\n", total - fails, total);
    return fails ? 1 : 0;
}
