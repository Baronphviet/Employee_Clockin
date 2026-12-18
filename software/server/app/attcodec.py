"""Cầu nối ctypes tới module mã máy libattcodec (.so / .dll).

Server ưu tiên dùng đúng thư viện nhị phân đã biên dịch (cùng mã với firmware
ESP32-CAM). Nếu không nạp được, dùng bản tái tạo từ dịch ngược (attcodec_py).
"""
from __future__ import annotations

import ctypes
import os
import sys
from pathlib import Path

from . import attcodec_py as _py

HEADER_SIZE = _py.HEADER_SIZE
STATUS_NAMES = {0: "ON_TIME", 1: "LATE", 2: "EARLY_LEAVE", 3: "NORMAL_OUT"}
ERROR_NAMES = {0: "OK", -1: "NULL", -2: "BAD_MAGIC", -3: "BAD_VERSION", -4: "BAD_CRC", -5: "BAD_LENGTH"}

_ROOT = Path(__file__).resolve().parents[3]


def _candidate_paths():
    env = os.environ.get("ATTCODEC_LIB")
    if env:
        yield Path(env)
    name = "attcodec.dll" if sys.platform == "win32" else "libattcodec.so"
    yield _ROOT / "firmware" / "reverse-engineering" / "build" / name
    yield Path(__file__).resolve().parent / name


def _load():
    if os.environ.get("ATTCODEC_FORCE_PY") == "1":
        return None
    for p in _candidate_paths():
        if p.exists():
            try:
                lib = ctypes.CDLL(str(p))
            except OSError:
                continue
            lib.att_crc16.restype = ctypes.c_uint16
            lib.att_crc16.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
            lib.att_pack_header.restype = ctypes.c_int
            lib.att_pack_header.argtypes = [ctypes.c_char_p, ctypes.c_uint16, ctypes.c_uint32,
                                            ctypes.c_uint32, ctypes.c_uint8]
            lib.att_unpack_header.restype = ctypes.c_int
            lib.att_unpack_header.argtypes = [ctypes.c_char_p] + [ctypes.c_void_p] * 4
            if hasattr(lib, "att_unpack_header_ex"):  # v1.1 (an toàn độ dài)
                lib.att_unpack_header_ex.restype = ctypes.c_int
                lib.att_unpack_header_ex.argtypes = [ctypes.c_char_p, ctypes.c_size_t] + [ctypes.c_void_p] * 4
            lib.att_classify.restype = ctypes.c_int
            lib.att_classify.argtypes = [ctypes.c_int] * 5 + [ctypes.POINTER(ctypes.c_int)]
            return lib
    return None


_lib = _load()
BACKEND = "native" if _lib else "python-reconstructed"


def crc16(data: bytes) -> int:
    if _lib is None:
        return _py.crc16(data)
    return _lib.att_crc16(data, len(data))


def pack_header(device_id: int, ts: int, payload_len: int, flags: int = 0) -> bytes:
    if _lib is None:
        return _py.pack_header(device_id, ts, payload_len, flags)
    buf = ctypes.create_string_buffer(HEADER_SIZE)
    _lib.att_pack_header(buf, device_id & 0xFFFF, ts & 0xFFFFFFFF,
                         payload_len & 0xFFFFFFFF, flags & 0xFF)
    return buf.raw


def unpack_header(buf: bytes):
    if _lib is None:
        return _py.unpack_header(buf)
    if buf is None:
        return -1, None
    buf = bytes(buf)
    dev, fl = ctypes.c_uint16(), ctypes.c_uint8()
    ts, ln = ctypes.c_uint32(), ctypes.c_uint32()
    ptrs = [ctypes.addressof(x) for x in (dev, ts, ln, fl)]
    if hasattr(_lib, "att_unpack_header_ex"):
        code = _lib.att_unpack_header_ex(buf, len(buf), *ptrs)
    elif len(buf) < HEADER_SIZE:
        return -5, None
    else:
        code = _lib.att_unpack_header(buf[:HEADER_SIZE], *ptrs)
    if code != 0:
        return code, None
    return 0, {"device_id": dev.value, "ts": ts.value, "payload_len": ln.value,
               "flags": fl.value}


def classify(minute_of_day: int, is_checkin: bool, shift_start: int,
             shift_end: int, grace: int) -> tuple[int, int]:
    if _lib is None:
        return _py.classify(minute_of_day, is_checkin, shift_start, shift_end, grace)
    off = ctypes.c_int(0)
    st = _lib.att_classify(minute_of_day, 1 if is_checkin else 0, shift_start,
                           shift_end, grace, ctypes.byref(off))
    return st, off.value
