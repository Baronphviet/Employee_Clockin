"""Unit test module att_codec (bản native nếu có, nếu không là bản tái tạo)."""
from app import attcodec, attcodec_py


def test_crc_known_vector():
    assert attcodec.crc16(b"123456789") == 0x29B1
    assert attcodec_py.crc16(b"123456789") == 0x29B1


def test_pack_unpack_roundtrip():
    h = attcodec.pack_header(3, 1765500000, 2048, 1)
    assert len(h) == 16 and h[:2] == b"FA"
    code, meta = attcodec.unpack_header(h)
    assert code == 0 and meta == {"device_id": 3, "ts": 1765500000, "payload_len": 2048, "flags": 1}


def test_unpack_errors():
    h = bytearray(attcodec.pack_header(1, 2, 3))
    h[9] ^= 0xFF
    assert attcodec.unpack_header(bytes(h))[0] == -4
    assert attcodec.unpack_header(b"\x00" * 16)[0] == -2
    assert attcodec.unpack_header(b"short")[0] == -5
    assert attcodec_py.unpack_header(b"short")[0] == -5


def test_classify_matches_python():
    for m in (0, 479, 490, 491, 1019, 1020, 1439):
        for chk in (True, False):
            assert attcodec.classify(m, chk, 480, 1020, 10) == attcodec_py.classify(m, chk, 480, 1020, 10)
