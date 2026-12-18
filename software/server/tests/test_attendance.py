"""Unit test nghiệp vụ chấm công."""
from datetime import datetime, timedelta

import pytest

from app.attendance import AttendanceService
from app.db import Database


@pytest.fixture
def svc():
    db = Database(":memory:")
    db.create_employee({"code": "NV1", "name": "A"})
    db.create_employee({"code": "NV2", "name": "B"})
    return AttendanceService(db, shift_start=480, shift_end=1020, grace=10, cooldown_s=60)


D = datetime(2026, 12, 14)


def test_first_scan_is_in_on_time(svc):
    r = svc.record(1, D.replace(hour=7, minute=55))
    assert r["kind"] == "IN" and r["status"] == "ON_TIME" and not r["duplicate"]


def test_late_checkin(svc):
    r = svc.record(1, D.replace(hour=8, minute=30))
    assert r["status"] == "LATE" and r["minutes_off"] == 30


def test_duplicate_within_cooldown(svc):
    t = D.replace(hour=8)
    svc.record(1, t)
    r = svc.record(1, t + timedelta(seconds=30))
    assert r["duplicate"] is True
    assert len(svc.db.list_attendance()) == 1


def test_second_scan_too_early_then_out_after_shift(svc):
    svc.record(1, D.replace(hour=8))
    # Trong 20 phút đầu -> bỏ qua chống nhầm
    r20 = svc.record(1, D.replace(hour=8, minute=10))
    assert r20["duplicate"] is True and r20["reason"] == "in_cooldown_20m"
    # Sau 20 phút nhưng chưa hết ca -> chưa cho chấm ra
    r_early = svc.record(1, D.replace(hour=16, minute=0))
    assert r_early["duplicate"] is True and r_early["reason"] == "too_early_out"
    # Hết ca -> ghi OUT đúng 1 lần
    r_out = svc.record(1, D.replace(hour=17, minute=5))
    assert r_out["kind"] == "OUT" and r_out["status"] == "NORMAL_OUT" and not r_out["duplicate"]
    # Quét tiếp -> chặn vì đã chấm ra ca này
    r_dup_out = svc.record(1, D.replace(hour=17, minute=15))
    assert r_dup_out["duplicate"] is True and r_dup_out["reason"] == "already_checked_out"


def test_out_after_shift_normal(svc):
    svc.record(1, D.replace(hour=8))
    assert svc.record(1, D.replace(hour=17, minute=30))["status"] == "NORMAL_OUT"


def test_new_day_resets_to_in(svc):
    svc.record(1, D.replace(hour=8))
    svc.record(1, D.replace(hour=17))
    r = svc.record(1, (D + timedelta(days=1)).replace(hour=8))
    assert r["kind"] == "IN"


def test_daily_summary(svc):
    svc.record(1, D.replace(hour=8, minute=30))
    s = svc.daily_summary(D.date().isoformat())
    assert s == {"day": "2026-12-14", "total_employees": 2, "present": 1, "absent": 1,
                 "late": 1, "on_leave": 0, "on_time": 0, "events": 1}


def test_monthly_report(svc):
    for d in range(3):
        day = D + timedelta(days=d)
        svc.record(1, day.replace(hour=8, minute=20 if d == 0 else 0))
        svc.record(1, day.replace(hour=16, minute=50), manual=True)
    rep = {r["employee_id"]: r for r in svc.monthly_report("2026-12")}
    assert rep[1]["days_present"] == 3
    assert rep[1]["late_count"] == 1 and rep[1]["late_minutes"] == 20
    assert rep[1]["early_leave_count"] == 3
    assert rep[2]["days_present"] == 0
