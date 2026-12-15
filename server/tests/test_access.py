"""Unit test kiểm soát ra vào (trạm RFID + PIN + khuôn mặt + cửa)."""
from datetime import datetime

import pytest

from app.access import AccessService, ascii_line
from app.attendance import AttendanceService
from app.auth import hash_secret
from app.db import Database
from app.hr import HRService
from app.iot import IoTPublisher


class Clock:
    def __init__(self, dt):
        self.t = dt.timestamp()

    def __call__(self):
        return self.t


@pytest.fixture
def env():
    db = Database(":memory:")
    db.create_employee({"code": "NV1", "name": "Nguyễn Văn An", "rfid_uid": "01:02:03:04"})
    db.create_employee({"code": "NV2", "name": "Trần Bình", "rfid_uid": "11223344"})
    db.q("UPDATE employees SET pin_hash=? WHERE id=1", (hash_secret("1234", rounds=1000),))
    hr = HRService(db, (480, 1020, 10))
    att = AttendanceService(db, 480, 1020, 10, 60, shift_resolver=hr.shift_for, leave_resolver=hr.leave_on)
    iot = IoTPublisher()
    clock = Clock(datetime(2026, 12, 14, 8, 2))
    acc = AccessService(db, hr, att, iot, clock=clock)
    acc.ensure_default_zones()  # station-01 cửa chính (ai cũng vào), station-02 phòng server (PIN + mặt + ca)
    db.q("INSERT INTO zone_permissions(zone_id, employee_id) VALUES (2, 1)")
    return db, acc, iot, clock


def test_ascii_line():
    assert ascii_line("Nguyễn Văn Đức") == "Nguyen Van Duc"
    assert len(ascii_line("x" * 40)) == 21


def test_entrance_grants_and_records_attendance(env):
    db, acc, iot, _ = env
    r = acc.scan("station-01", "1:2:3:4")
    assert r["decision"] == "GRANTED" and r["unlock_ms"] == 5000
    assert r["attendance"]["kind"] == "IN" and r["attendance"]["status"] == "ON_TIME"
    assert r["lines"][0] == "Xin chao An" and r["lines"][-1] == "Phep con: 12 ngay"
    assert iot.events[-1]["type"] == "access"
    assert db.rows("SELECT result FROM access_logs")[-1]["result"] == "GRANTED"


def test_unknown_card_and_bruteforce_alert(env):
    _, acc, iot, _ = env
    for _ in range(3):
        r = acc.scan("station-01", "AA:BB:CC:DD")
    assert r["decision"] == "DENIED" and r["lines"][0] == "THE KHONG HOP LE"
    assert iot.events[-1]["type"] == "access_alert"


def test_unbound_station(env):
    _, acc, _, _ = env
    assert acc.scan("station-99", "01:02:03:04")["decision"] == "DENIED"


def test_restricted_zone_permission(env):
    _, acc, _, _ = env
    r = acc.scan("station-02", "11:22:33:44")  # NV2 không có quyền phòng server
    assert r["decision"] == "DENIED" and "quyền" in r["reason"]


def test_restricted_zone_needs_pin_then_face(env):
    _, acc, _, clock = env
    assert acc.scan("station-02", "01:02:03:04")["decision"] == "NEED_PIN"
    assert acc.scan("station-02", "01:02:03:04", pin="0000")["decision"] == "DENIED"
    r = acc.scan("station-02", "01:02:03:04", pin="1234")
    assert r["decision"] == "NEED_FACE" and r["camera_id"] == "esp32cam-01"
    acc.note_face(1, "esp32cam-01")
    r = acc.scan("station-02", "01:02:03:04", pin="1234")
    assert r["decision"] == "GRANTED" and r["method"] == "RFID+PIN+FACE"
    assert r["attendance"] is None  # phòng server không phải cửa chấm công
    clock.t += 30  # khuôn mặt cũ hơn 20 giây không còn giá trị
    assert acc.scan("station-02", "01:02:03:04", pin="1234")["decision"] == "NEED_FACE"


def test_face_from_wrong_camera_rejected(env):
    _, acc, _, _ = env
    acc.note_face(1, "camera-khac")
    assert acc.scan("station-02", "01:02:03:04", pin="1234")["decision"] == "NEED_FACE"


def test_outside_shift_denied(env):
    _, acc, _, clock = env
    clock.t = datetime(2026, 12, 14, 22, 0).timestamp()
    r = acc.scan("station-02", "01:02:03:04", pin="1234")
    assert r["decision"] == "DENIED" and "Ngoài giờ ca" in r["reason"]


def test_resigned_employee_denied(env):
    db, acc, _, _ = env
    db.update_employee(2, {"contract_type": "RESIGNED"})
    assert acc.scan("station-01", "11:22:33:44")["decision"] == "DENIED"


def test_door_forced_vs_after_unlock(env):
    _, acc, iot, clock = env
    assert acc.door("station-01", True)["alert"] is True
    assert iot.events[-1]["type"] == "door_forced"
    acc.scan("station-01", "01:02:03:04")
    clock.t += 3
    assert acc.door("station-01", True)["alert"] is False
    assert acc.door("station-01", False)["alert"] is False


def test_zone_crud(env):
    _, acc, _, _ = env
    z = acc.save_zone({"name": "Kho", "device_id": "station-03", "employee_ids": [1, 2]})
    assert sorted(z["employee_ids"]) == [1, 2]
    z = acc.save_zone({"name": "Kho", "device_id": "station-03", "employee_ids": [2]}, z["id"])
    assert z["employee_ids"] == [2]
    acc.delete_zone(z["id"])
    assert acc.get_zone(z["id"]) is None
