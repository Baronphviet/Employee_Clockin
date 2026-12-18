/* So sánh bản C tái tạo với thư viện mã máy (liên kết động tới build/libattcodec.so) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../src/att_codec.h"
uint16_t r_crc16(const uint8_t *, size_t);
int r_pack_header(uint8_t *, uint16_t, uint32_t, uint32_t, uint8_t);
int r_unpack_header(const uint8_t *, uint16_t *, uint32_t *, uint32_t *, uint8_t *);
int r_classify(int, int, int, int, int, int *);

int main(void) {
    srand(12345);
    long n = 0, bad = 0;
    for (int t = 0; t < 20000; t++) {
        uint8_t buf[64]; size_t len = rand() % 64;
        for (size_t i = 0; i < len; i++) buf[i] = rand();
        n++; if (att_crc16(buf, len) != r_crc16(buf, len)) bad++;
        uint8_t a[16], b[16];
        uint16_t d = rand(); uint32_t ts = rand() * 2u + 1, pl = rand(); uint8_t f = rand();
        att_pack_header(a, d, ts, pl, f); r_pack_header(b, d, ts, pl, f);
        n++; if (memcmp(a, b, 16)) bad++;
        a[rand() % 16] ^= 1u << (rand() % 8);
        uint16_t d1, d2; uint32_t t1, t2, l1, l2; uint8_t f1, f2;
        n++; if (att_unpack_header(a, &d1, &t1, &l1, &f1) != r_unpack_header(a, &d2, &t2, &l2, &f2)) bad++;
    }
    for (int m = 0; m < 1440; m++) for (int c = 0; c < 2; c++) {
        int o1 = -1, o2 = -2;
        n++; if (att_classify(m, c, 480, 1020, 10, &o1) != r_classify(m, c, 480, 1020, 10, &o2) || o1 != o2) bad++;
    }
    printf("So sanh ma may vs ma tai tao: %ld truong hop, %ld sai khac\n", n, bad);
    return bad != 0;
}
