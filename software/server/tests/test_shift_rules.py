"""Unit test nghiệp vụ đa ca, ca đêm, ràng buộc 3 giờ, khóa 20 phút, vắng không phép & đồng bộ LCD."""
from datetime import datetime, timedelta

from app.access import AccessService
from app.attendance import AttendanceService
from app.db import Database
from app.hr import HRError, HRService
from app.iot import IoTPublisher

KEY = {"X-Api-Key": "esp32-demo-key"}


def _setup_direct():
    db = Database(":memory:")
    hr = HRService(db, (480, 1020, 10))
    hr.ensure_default_shifts()
    att = AttendanceService(
        db, 480, 1020, 10, 60,
        shift_resolver=hr.shift_for, leave_resolver=hr.leave_on, shifts_resolver=hr.shifts_for,
    )
    return db, hr, att


def test_night_shift_create_and_record():
    db, hr, att = _setup_direct()
    night = [s for s in hr.list_shifts() if s["name"] == "Ca đêm"][0]
    assert night["start"] == "22:00" and night["end"] == "06:00" and night["overnight"] is True
    emp = db.create_employee({"code": "NV_DEM", "name": "Ca Đêm", "shift_ids": [night["id"]]})

    # Chấm trước 22:00 hơn 30 phút (21:15) -> từ chối
    r0 = att.record(emp["id"], datetime(2026, 12, 14, 21, 15))
    assert not r0["recorded"] and r0["reason"] == "outside_shift_window"

    # Chấm vào trong cửa sổ -30p (21:40) -> ON_TIME
    r1 = att.record(emp["id"], datetime(2026, 12, 14, 21, 40))
    assert r1["recorded"] and r1["kind"] == "IN" and r1["status"] == "ON_TIME" and r1["day"] == "2026-12-14"

    # Quét lại sau 10 phút -> khóa chống nhầm 20p
    r_cd = att.record(emp["id"], datetime(2026, 12, 14, 21, 50))
    assert not r_cd["recorded"] and r_cd["reason"] == "in_cooldown_20m"

    # Quét lúc 05:30 sáng hôm sau (sau 20p nhưng chưa hết ca 06:00) -> too_early_out
    r_early = att.record(emp["id"], datetime(2026, 12, 15, 5, 30))
    assert not r_early["recorded"] and r_early["reason"] == "too_early_out"

    # Quét lúc 06:05 sáng hôm sau -> ghi 1 lần OUT cho ca đêm 2026-12-14
    r_out = att.record(emp["id"], datetime(2026, 12, 15, 6, 5))
    assert r_out["recorded"] and r_out["kind"] == "OUT" and r_out["status"] == "NORMAL_OUT" and r_out["day"] == "2026-12-14"

    # Quét lần tiếp theo lúc 06:15 -> chặn already_checked_out
    r_dup = att.record(emp["id"], datetime(2026, 12, 15, 6, 15))
    assert not r_dup["recorded"] and r_dup["reason"] == "already_checked_out"


def test_night_shift_late_minutes():
    db, hr, att = _setup_direct()
    night = [s for s in hr.list_shifts() if s["name"] == "Ca đêm"][0]
    emp = db.create_employee({"code": "NV_LATE", "name": "Muộn Đêm", "shift_ids": [night["id"]]})
    r = att.record(emp["id"], datetime(2026, 12, 14, 22, 25))
    assert r["recorded"] and r["kind"] == "IN" and r["status"] == "LATE" and r["minutes_off"] == 25


def test_two_shifts_per_employee_and_3h_gap_constraint():
    db, hr, att = _setup_direct()
    s1 = hr.create_shift("Ca sáng rút gọn", "06:00", "12:00", 5)
    s2_bad = hr.create_shift("Ca chiều sát", "14:00", "19:00", 5)  # cách 12:00 -> 14:00 chỉ 2 tiếng (< 3 tiếng)
    s2_ok = hr.create_shift("Ca chiều chuẩn", "16:00", "21:00", 5)  # cách 12:00 -> 16:00 là 4 tiếng (>= 3 tiếng)

    # Cấm gán 2 ca cách nhau < 3 tiếng
    try:
        hr.validate_employee_shifts([s1["id"], s2_bad["id"]])
        raise AssertionError("Phải chặn 2 ca cách nhau dưới 3 tiếng")
    except HRError as e:
        assert e.status == 422 and "3 tiếng" in e.detail

    # Cho phép gán 2 ca cách nhau >= 3 tiếng và chấm độc lập cả 2 ca trong ngày
    hr.validate_employee_shifts([s1["id"], s2_ok["id"]])
    emp = db.create_employee({"code": "NV_2CA", "name": "Hai Ca", "shift_ids": [s1["id"], s2_ok["id"]]})

    assert att.record(emp["id"], datetime(2026, 12, 14, 5, 50))["kind"] == "IN"
    assert att.record(emp["id"], datetime(2026, 12, 14, 12, 5))["kind"] == "OUT"
    assert att.record(emp["id"], datetime(2026, 12, 14, 15, 45))["kind"] == "IN"
    assert att.record(emp["id"], datetime(2026, 12, 14, 21, 10))["kind"] == "OUT"
    assert len(db.list_attendance("2026-12-14", "2026-12-14", emp["id"])) == 4


def test_api_rejects_shifts_closer_than_3h_and_emits_display_events(client, jpeg_factory):
    # API chặn gán 2 ca cách nhau < 3 tiếng (Ca sáng 06:00-14:00 và Ca chiều 14:00-22:00)
    shifts = {s["name"]: s for s in client.get("/api/shifts").json()}
    r_bad = client.post(
        "/api/employees",
        json={"code": "NV3H", "name": "Test Gap", "shift_ids": [shifts["Ca sáng"]["id"], shifts["Ca chiều"]["id"]]},
    )
    assert r_bad.status_code == 422

    # Tạo 1 ca khớp ngay giờ hiện tại để kiểm tra /api/iot/display-events phát khi chấm mặt & ngoài giờ ca
    now = datetime.now()
    sh_now = client.post(
        "/api/shifts",
        json={
            "name": "CaLiveDisplay",
            "start": (now - timedelta(minutes=5)).strftime("%H:%M"),
            "end": (now + timedelta(minutes=120)).strftime("%H:%M"),
            "grace": 15,
        },
    ).json()
    emp = client.post(
        "/api/employees",
        json={"code": "NV_DISP", "name": "Nguyễn Hiển Thị", "shift_ids": [sh_now["id"]]},
    ).json()
    files = {"image": ("f.jpg", jpeg_factory((0, 0, 255)), "image/jpeg")}
    assert client.post(f"/api/employees/{emp['id']}/faces", files=files).status_code == 201

    rec1 = client.post("/api/recognize", files=files).json()
    assert rec1["attendance"]["recorded"] is True

    # Lần quét lại ngay sau -> in_cooldown_20m + tạo display event INFO
    rec2 = client.post("/api/recognize", files=files).json()
    assert rec2["attendance"]["reason"] == "in_cooldown_20m"

    events = client.get("/api/iot/display-events?after=0", headers=KEY).json()
    assert len(events) >= 2
    assert events[-2]["decision"] == "GRANTED" and events[-2]["source"] == "FACE"
    assert events[-1]["decision"] == "INFO" and events[-1]["status"] == "in_cooldown_20m"


def test_access_scan_returns_denied_outside_shift():
    db = Database(":memory:")
    hr = HRService(db, (480, 1020, 10))
    hr.ensure_default_shifts()
    att = AttendanceService(
        db, 480, 1020, 10, 60,
        shift_resolver=hr.shift_for, leave_resolver=hr.leave_on, shifts_resolver=hr.shifts_for,
    )
    hc = [s for s in hr.list_shifts() if s["name"] == "Hành chính"][0]
    db.create_employee({"code": "NV1", "name": "An", "rfid_uid": "01:02:03:04", "shift_ids": [hc["id"]]})
    acc = AccessService(db, hr, att, IoTPublisher(), clock=lambda: datetime(2026, 12, 14, 21, 0).timestamp())
    acc.ensure_default_zones()
    r = acc.scan("station-01", "01:02:03:04")
    assert r["decision"] == "DENIED" and any("NGOAI GIO CA" in ln for ln in r["lines"])
