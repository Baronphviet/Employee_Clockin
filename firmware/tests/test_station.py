"""Kiểm thử trạm nhân viên (firmware/station): sơ đồ chân khớp sketch và cầu nối MQTT của trạm."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import wokwi_bridge as wb  # noqa: E402

ST = ROOT / "firmware" / "station"


def pins() -> dict:
    src = (ST / "sketch.ino").read_text(encoding="utf-8")
    return {m[0]: int(m[1]) for m in re.findall(r"#define\s+(PIN_\w+)\s+(\d+)", src)}


def conns() -> set:
    d = json.loads((ST / "diagram.json").read_text(encoding="utf-8"))
    c = {(a, b) for a, b, *_ in d["connections"]}
    return c | {(b, a) for a, b in c}


def test_diagram_parts_exist():
    d = json.loads((ST / "diagram.json").read_text(encoding="utf-8"))
    types = {p["type"] for p in d["parts"]}
    assert {"board-esp32-devkit-c-v4", "board-mfrc522", "wokwi-lcd2004",
            "wokwi-pir-motion-sensor", "wokwi-membrane-keypad",
            "wokwi-relay-module", "wokwi-buzzer", "wokwi-slide-switch"} <= types
    lcds = {p["id"]: p for p in d["parts"] if p["type"] == "wokwi-lcd2004"}
    assert len(lcds) == 2
    assert lcds["lcdMain"]["attrs"]["i2cAddress"] == "0x27"
    assert lcds["lcdStatus"]["attrs"]["i2cAddress"] == "0x26"


def test_wiring_matches_sketch_pins():
    p, c = pins(), conns()
    expect = {
        "rfid1:SDA": p["PIN_RC522_SS"], "rfid1:RST": p["PIN_RC522_RST"], "rfid1:SCK": p["PIN_SCK"],
        "rfid1:MISO": p["PIN_MISO"], "rfid1:MOSI": p["PIN_MOSI"],
        "lcdMain:SDA": p["PIN_SDA"], "lcdMain:SCL": p["PIN_SCL"],
        "lcdStatus:SDA": p["PIN_SDA"], "lcdStatus:SCL": p["PIN_SCL"],
        "pir1:OUT": p["PIN_PIR"],
        "relay1:IN": p["PIN_RELAY"], "bz1:2": p["PIN_BUZZER"], "door1:2": p["PIN_DOOR"],
        "keypad1:R1": p["PIN_ROW1"], "keypad1:R2": p["PIN_ROW2"], "keypad1:R3": p["PIN_ROW3"], "keypad1:R4": p["PIN_ROW4"],
        "keypad1:C1": p["PIN_COL1"], "keypad1:C2": p["PIN_COL2"], "keypad1:C3": p["PIN_COL3"], "keypad1:C4": p["PIN_COL4"],
    }
    for part_pin, gpio in expect.items():
        assert (part_pin, f"esp:{gpio}") in c, f"{part_pin} phải nối GPIO{gpio}"
    assert ("rfid1:3.3V", "esp:3V3") in c  # RC522 chỉ chịu 3,3 V


def test_no_pin_used_twice_and_safe_gpio():
    p = pins()
    used = list(p.values())
    assert len(used) == len(set(used)), "trùng chân GPIO"
    flash_pins = {6, 7, 8, 9, 10, 11}  # nối flash SPI trong module ESP32
    assert not flash_pins & set(used)
    assert p["PIN_DOOR"] in (34, 35, 36, 39)  # chân chỉ-vào: dùng cho cảm biến, không dùng làm output


def test_sketch_topics_match_bridge():
    src = (ST / "sketch.ino").read_text(encoding="utf-8")
    assert '"/station/"' in src and '"/scan"' in src and '"/door"' in src and "/reply" in src and '"/display"' in src
    assert 'TOPIC_ID  = "faceattend-do81edp"' in src
    lib = (ST / "libraries.txt").read_text(encoding="utf-8")
    for name in ("PubSubClient", "ArduinoJson", "MFRC522", "LiquidCrystal I2C", "Keypad"):
        assert name in lib


class FakeServer:
    def __init__(self, replies):
        self.replies, self.calls = list(replies), []

    def __call__(self, path, body, jpeg):
        self.calls.append((path, body, jpeg))
        return self.replies.pop(0)


EMP = {"id": 1, "code": "NV001", "name": "Nguyễn Văn An"}


def test_scan_granted_hides_real_name():
    srv = FakeServer([(200, {"decision": "GRANTED", "lines": ["Xin chao An", "Cua chinh", "VAO 08:01 Dung gio"],
                             "employee": EMP, "unlock_ms": 5000, "attendance": {"id": 9}})])
    out = wb.StationBridge(srv, log=lambda *_: None).handle_scan("station-01", b'{"uid":"01:02:03:04"}')
    assert out == {"decision": "GRANTED", "lines": ["Xin chao NV001", "Cua chinh", "VAO 08:01 Dung gio"], "unlock_ms": 5000}
    assert srv.calls == [("/api/access/scan", {"device_id": "station-01", "uid": "01:02:03:04"}, None)]
    assert "An" not in json.dumps(out).replace("NV001", "")


def test_need_pin_passes_through_and_pin_forwarded():
    srv = FakeServer([(200, {"decision": "NEED_PIN", "lines": ["Nguyen Van An", "Nhap PIN roi #"], "employee": EMP})])
    out = wb.StationBridge(srv, log=lambda *_: None).handle_scan("station-02", b'{"uid":"01:02:03:04","pin":"1234"}')
    assert out["decision"] == "NEED_PIN" and out["lines"][0] == "NV001"
    assert srv.calls[0][1]["pin"] == "1234"


def test_need_face_uses_webcam_then_rescans():
    srv = FakeServer([(200, {"decision": "NEED_FACE", "lines": ["x"], "employee": EMP, "camera_id": "esp32cam-01"}),
                      (200, {"recognized": True, "code": "NV001"}),
                      (200, {"decision": "GRANTED", "lines": ["Xin chao An"], "employee": EMP, "unlock_ms": 5000})])
    out = wb.StationBridge(srv, camera=lambda: b"\xff\xd8jpeg", log=lambda *_: None).handle_scan(
        "station-02", b'{"uid":"01:02:03:04","pin":"1234"}')
    assert out["decision"] == "GRANTED"
    assert [c[0] for c in srv.calls] == ["/api/access/scan", "/api/devices/esp32cam-01/face-check", "/api/access/scan"]
    assert srv.calls[1][2] == b"\xff\xd8jpeg"


def test_need_face_without_camera_is_denied():
    srv = FakeServer([(200, {"decision": "NEED_FACE", "lines": [], "employee": EMP, "camera_id": "esp32cam-01"})])
    out = wb.StationBridge(srv, camera=None, log=lambda *_: None).handle_scan("station-02", b'{"uid":"01:02:03:04"}')
    assert out["decision"] == "DENIED" and len(srv.calls) == 1


def test_bad_payload_and_server_error():
    br = wb.StationBridge(FakeServer([(401, {"detail": "Sai API key thiết bị"})]), log=lambda *_: None)
    assert br.handle_scan("station-01", b"not json")["decision"] == "ERROR"
    out = br.handle_scan("station-01", b'{"uid":"01:02:03:04"}')
    assert out == {"decision": "ERROR", "lines": ["LOI SERVER", "HTTP 401"], "unlock_ms": 0}


def test_door_forced_alarm_and_normal():
    srv = FakeServer([(200, {"alert": True, "lines": ["CANH BAO", "Cua bi mo trai phep"]}), (200, {"alert": False})])
    br = wb.StationBridge(srv, log=lambda *_: None)
    assert br.handle_door("station-01", b'{"open":1}')["decision"] == "ALARM"
    assert br.handle_door("station-01", b'{"open":0}') is None
    assert srv.calls[1][1] == {"device_id": "station-01", "open": False}
    assert br.handle_door("station-01", b"rac") is None


def test_need_face_still_unrecognized_becomes_denied():
    srv = FakeServer([(200, {"decision": "NEED_FACE", "lines": ["Nguyen Van An"], "employee": EMP, "camera_id": "c1"}),
                      (200, {"recognized": False, "reason": "no_face"}),
                      (200, {"decision": "NEED_FACE", "lines": ["Nguyen Van An"], "employee": EMP, "camera_id": "c1"})])
    out = wb.StationBridge(srv, camera=lambda: b"jpg", log=lambda *_: None).handle_scan("station-02", b'{"uid":"01:02:03:04"}')
    assert out["decision"] == "DENIED" and out["lines"] == ["NV001", "KHONG NHAN RA MAT", "Thu lai"]


def test_no_names_that_clash_with_arduino_libraries():
    """Lỗi thật khi biên dịch lần đầu trên Wokwi (13/12/2026): Keypad.h đã có `IDLE` (enum KeyState)
    và unistd.h đã có hàm `alarm()`, nên sketch không được tự khai báo các tên này."""
    src = (ST / "sketch.ino").read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/|//[^\n]*|\"(?:\\.|[^\"\\])*\"", "", src, flags=re.S)
    for name in ("IDLE", "PRESSED", "HOLD", "RELEASED", "alarm"):
        assert not re.search(r"\b%s\b" % name, code), f"'{name}' trùng tên trong thư viện Arduino"
