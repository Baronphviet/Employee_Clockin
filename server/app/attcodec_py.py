"""Bản tái tạo (reconstructed) bằng Python của thư viện nhị phân libattcodec.

File này được viết lại TỪ KẾT QUẢ DỊCH NGƯỢC mã máy
(reverse-engineering/build/03_*.asm), không nhìn mã nguồn C gốc.
Xem phân tích chi tiết: docs/05-ky-nghe-nguoc/02-phan-tich-ma-may.md

Nó vừa là tài liệu hoá hành vi của mã máy, vừa là bản dự phòng (fallback)
khi máy không nạp được .so/.dll. Kiểm thử vi sai (differential testing)
trong reverse-engineering/tests/test_differential.py chứng minh hai bản cho
kết quả giống hệt nhau.
"""
from __future__ import annotations

import struct

HEADER_SIZE = 16
MAGIC = 0x4146          # hằng 0x4146 thấy ở lệnh cmp trong att_unpack_header
VERSION = 1

OK, ERR_NULL, ERR_MAGIC, ERR_VERSION, ERR_CRC, ERR_LEN = 0, -1, -2, -3, -4, -5
ON_TIME, LATE, EARLY_LEAVE, NORMAL_OUT = 0, 1, 2, 3


def crc16(data: bytes | None) -> int:
    """att_crc16 @0x1120: init 0xFFFF, poly 0x1021 (xor si,0x1021),
    dịch trái, 8 vòng/byte, không đảo bit -> CRC-16/CCITT-FALSE."""
    crc = 0xFFFF
    if not data:
        return crc
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc


def pack_header(device_id: int, ts: int, payload_len: int, flags: int = 0) -> bytes:
    """att_pack_header: ghi magic, version, flags, id, ts, len rồi CRC byte 0..13."""
    body = struct.pack("<HBBHII", MAGIC, VERSION, flags & 0xFF, device_id & 0xFFFF,
                       ts & 0xFFFFFFFF, payload_len & 0xFFFFFFFF)
    return body + struct.pack("<H", crc16(body))


def unpack_header(buf: bytes | None):
    """att_unpack_header: trả (code, dict|None). Thứ tự kiểm tra lấy từ asm:
    NULL -> magic -> version -> CRC."""
    if buf is None:
        return ERR_NULL, None
    if len(buf) < HEADER_SIZE:  # hành vi của att_unpack_header_ex (v1.1)
        return ERR_LEN, None
    magic, ver, flags, dev, ts, length, crc = struct.unpack("<HBBHIIH", buf[:HEADER_SIZE])
    if magic != MAGIC:
        return ERR_MAGIC, None
    if ver != VERSION:
        return ERR_VERSION, None
    if crc != crc16(buf[:14]):
        return ERR_CRC, None
    return OK, {"device_id": dev, "ts": ts, "payload_len": length, "flags": flags}


def classify(minute_of_day: int, is_checkin: bool, shift_start: int,
             shift_end: int, grace: int) -> tuple[int, int]:
    """att_classify @0x1300 (5 nhánh rẽ):
    vào ca: muộn nếu phút > start+grace, số phút muộn = phút - start;
    ra ca : về sớm nếu phút < end, số phút = end - phút."""
    if is_checkin:
        if minute_of_day > shift_start + grace:
            return LATE, minute_of_day - shift_start
        return ON_TIME, 0
    if minute_of_day < shift_end:
        return EARLY_LEAVE, shift_end - minute_of_day
    return NORMAL_OUT, 0
