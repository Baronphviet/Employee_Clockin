"""Test bộ giả lập ESP32-CAM: header đúng định dạng firmware."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulator"))
import esp32_sim  # noqa: E402
from app import attcodec  # noqa: E402


def test_request_has_valid_packet():
    req = esp32_sim.build_request("http://x/api/devices/d/frame", "k", b"JPEGDATA", device_id=5, ts=1000)
    code, meta = attcodec.unpack_header(bytes.fromhex(req.get_header("X-fa-packet")))
    assert code == 0 and meta == {"device_id": 5, "ts": 1000, "payload_len": 8, "flags": 1}
    assert req.get_header("X-api-key") == "k" and req.data == b"JPEGDATA"


def test_corrupt_packet_fails_crc():
    req = esp32_sim.build_request("http://x", "k", b"J", corrupt=True)
    assert attcodec.unpack_header(bytes.fromhex(req.get_header("X-fa-packet")))[0] == -4


def test_led_symbol():
    assert esp32_sim.led_symbol({"led": "green"}) == "🟢"
    assert esp32_sim.led_symbol({}) == "⚪"
