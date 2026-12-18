"""Kiểm thử vi sai: mã máy (libattcodec) vs bản tái tạo từ dịch ngược.

Nếu với hàng nghìn đầu vào ngẫu nhiên + biên, hai bản cho kết quả giống hệt,
ta có bằng chứng bản phân tích/tái tạo hiểu đúng hành vi của mã máy.
"""
import ctypes
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "software" / "server"))
from app import attcodec_py as recon  # noqa: E402

LIB = ROOT / "firmware" / "reverse-engineering" / "build" / ("attcodec.dll" if sys.platform == "win32" else "libattcodec.so")
pytestmark = pytest.mark.skipif(not LIB.exists(), reason="chưa build thư viện mã máy (chạy build.sh)")


@pytest.fixture(scope="module")
def lib():
    l = ctypes.CDLL(str(LIB))
    l.att_crc16.restype = ctypes.c_uint16
    l.att_crc16.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
    l.att_pack_header.argtypes = [ctypes.c_char_p, ctypes.c_uint16, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint8]
    l.att_unpack_header.argtypes = [ctypes.c_char_p] + [ctypes.c_void_p] * 4
    l.att_classify.argtypes = [ctypes.c_int] * 5 + [ctypes.POINTER(ctypes.c_int)]
    return l


def test_crc16_random(lib):
    rnd = random.Random(42)
    for _ in range(2000):
        data = bytes(rnd.getrandbits(8) for _ in range(rnd.randint(0, 64)))
        assert lib.att_crc16(data, len(data)) == recon.crc16(data)


def test_pack_header_random(lib):
    rnd = random.Random(7)
    for _ in range(1000):
        args = (rnd.getrandbits(16), rnd.getrandbits(32), rnd.getrandbits(32), rnd.getrandbits(8))
        buf = ctypes.create_string_buffer(16)
        assert lib.att_pack_header(buf, *args) == 16
        assert buf.raw == recon.pack_header(*args)


def test_unpack_mutations(lib):
    """Lật ngẫu nhiên 1 bit -> mã lỗi của hai bản phải trùng nhau."""
    rnd = random.Random(1)
    for _ in range(1000):
        h = bytearray(recon.pack_header(rnd.getrandbits(16), rnd.getrandbits(32), rnd.getrandbits(20)))
        i = rnd.randrange(16)
        h[i] ^= 1 << rnd.randrange(8)
        vals = [ctypes.c_uint16(), ctypes.c_uint32(), ctypes.c_uint32(), ctypes.c_uint8()]
        code = lib.att_unpack_header(bytes(h), *[ctypes.addressof(v) for v in vals])
        assert code == recon.unpack_header(bytes(h))[0]


def test_unpack_ex_short_buffers(lib):
    """v1.1: mọi độ dài 0..16 -> cùng mã lỗi với bản tái tạo."""
    lib.att_unpack_header_ex.argtypes = [ctypes.c_char_p, ctypes.c_size_t] + [ctypes.c_void_p] * 4
    full = recon.pack_header(9, 123, 456, 1)
    for n in range(17):
        vals = [ctypes.c_uint16(), ctypes.c_uint32(), ctypes.c_uint32(), ctypes.c_uint8()]
        code = lib.att_unpack_header_ex(full[:n], n, *[ctypes.addressof(v) for v in vals])
        assert code == recon.unpack_header(full[:n])[0]


def test_classify_exhaustive(lib):
    """Duyệt toàn bộ 1440 phút trong ngày x 2 chiều x vài cấu hình ca."""
    for start, end, grace in [(480, 1020, 10), (420, 960, 0), (540, 1080, 15)]:
        for m in range(1440):
            for chk in (0, 1):
                off = ctypes.c_int(-99)
                st = lib.att_classify(m, chk, start, end, grace, ctypes.byref(off))
                assert (st, off.value) == recon.classify(m, bool(chk), start, end, grace)
