"""Kiểm thử mô phỏng Wokwi: cầu nối MQTT và tính nhất quán sơ đồ chân."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import wokwi_bridge as wb  # noqa: E402
from app import attcodec  # noqa: E402

WOKWI = ROOT / "firmware" / "wokwi"


def pins(src: str) -> dict:
    return {m[0]: int(m[1]) for m in re.findall(r"#define (PIN_\w+) (\d+)", src)}


def test_sketch_pins_match_real_firmware():
    real = pins((ROOT / "firmware/esp32cam/FaceAttendCam/FaceAttendCam.ino").read_text(encoding="utf-8"))
    sim = pins((WOKWI / "sketch.ino").read_text(encoding="utf-8"))
    for k in ("PIN_PIR", "PIN_BUTTON", "PIN_LED_OK", "PIN_LED_FAIL", "PIN_BUZZER", "PIN_FLASH"):
        assert sim[k] == real[k], k


def test_diagram_wiring_matches_sketch():
    d = json.loads((WOKWI / "diagram.json").read_text(encoding="utf-8"))
    conn = {(a, b) for a, b, *_ in d["connections"]} | {(b, a) for a, b, *_ in d["connections"]}
    p = pins((WOKWI / "sketch.ino").read_text(encoding="utf-8"))
    assert ("pir1:OUT", f"esp:{p['PIN_PIR']}") in conn
    assert ("btn1:1.r", f"esp:{p['PIN_BUTTON']}") in conn
    assert ("esp:%d" % p["PIN_LED_OK"], "r1:1") in conn and ("r1:2", "ledG:A") in conn
    assert ("esp:%d" % p["PIN_LED_FAIL"], "r2:1") in conn
    assert ("esp:%d" % p["PIN_BUZZER"], "bz1:2") in conn
    assert ("sw1:2", f"esp:{p['PIN_SOURCE']}") in conn
    ids = {x["id"] for x in d["parts"]}
    for a, b, *_ in d["connections"]:
        for end in (a, b):
            assert end.startswith("$") or end.split(":")[0] in ids, end


def test_sample_jpeg_is_valid_and_fits_mqtt_buffer():
    src = (WOKWI / "sample_jpeg.h").read_text(encoding="utf-8")
    n = int(re.search(r"SAMPLE_JPEG_LEN = (\d+)", src).group(1))
    data = bytes(int(x, 16) for x in re.findall(r"0x([0-9a-f]{2})", src))
    assert len(data) == n and data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9"
    assert n + 16 <= 16 + 4096  # vừa bộ đệm buf[] trong sketch


class Recorder:
    def __init__(self, status=200, body=None):
        self.calls, self.status = [], status
        self.body = body or {"ok": True, "led": "green", "name": "Nguyễn Văn An", "code": "NV001", "status": "ON_TIME"}

    def __call__(self, jpeg, header_hex):
        self.calls.append((jpeg, header_hex))
        return self.status, self.body


def test_trigger_uses_webcam_and_repacks_header():
    rec = Recorder()
    b = wb.Bridge(rec, camera=lambda: b"\xff\xd8WEBCAM", log=lambda *_: None)
    hdr = attcodec.pack_header(2, 77, 0, 0x01).hex()
    res = b.handle_trigger(json.dumps({"packet": hdr, "source": "webcam"}).encode())
    assert res == {"led": "green", "status": "ON_TIME", "code": "NV001"}  # không lộ họ tên
    jpeg, hx = rec.calls[0]
    code, meta = attcodec.unpack_header(bytes.fromhex(hx))
    assert code == 0 and meta == {"device_id": 2, "ts": 77, "payload_len": len(jpeg), "flags": 0x01 | wb.FLAG_BRIDGE}


def test_frame_forwarded_unchanged():
    rec = Recorder()
    jpeg = b"\xff\xd8SAMPLE\xff\xd9"
    hdr = attcodec.pack_header(2, 5, len(jpeg), 1)
    res = wb.Bridge(rec, log=lambda *_: None).handle_frame(hdr + jpeg)
    assert res["led"] == "green" and rec.calls[0] == (jpeg, hdr.hex())


def test_bad_packets_and_no_camera():
    b = wb.Bridge(Recorder(), camera=None, log=lambda *_: None)
    assert b.handle_trigger(b"not json")["led"] == "red"
    bad = bytearray(attcodec.pack_header(1, 1, 0)); bad[3] ^= 0xFF
    assert b.handle_trigger(json.dumps({"packet": bytes(bad).hex()}).encode())["status"] == "BAD_CRC"
    assert b.handle_trigger(json.dumps({"packet": attcodec.pack_header(1, 1, 0).hex()}).encode())["status"] == "NO_CAMERA"
    assert b.handle_frame(b"short")["status"] == "BAD_LENGTH"


def test_server_error_maps_to_red():
    assert wb.Bridge.public_result(401, {"detail": "x"}) == {"led": "red", "status": "HTTP_401", "code": ""}
