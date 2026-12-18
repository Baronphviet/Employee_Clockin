"""Unit test ca làm việc, nghỉ phép, bảng lương."""
from datetime import date, datetime

import pytest

from app.attendance import AttendanceService
from app.db import Database
from app.hr import HRError, HRService, weekdays_between


@pytest.fixture
def env():
    db = Database(":memory:")
    db.create_employee({"code": "NV1", "name": "An", "department": "IT", "base_salary": 22_000_000,
                        "allowance": 1_000_000})
    db.create_employee({"code": "NV2", "name": "Bình", "department": "IT"})
    hr = HRService(db, (480, 1020, 10))
    hr.ensure_default_shifts()
    att = AttendanceService(db, 480, 1020, 10, 60, shift_resolver=hr.shift_for, leave_resolver=hr.leave_on)
    return db, hr, att


def test_weekdays_between():
    assert len(weekdays_between(date(2026, 12, 14), date(2026, 12, 20))) == 5  # T2 -> CN


def test_shift_priority_override_default_company(env):
    db, hr, _ = env
    assert hr.shift_for(1, "2026-12-14")["name"] == "Mặc định"
    sang = [s for s in hr.list_shifts() if s["name"] == "Ca sáng"][0]
    db.update_employee(1, {"shift_id": sang["id"]})
    assert hr.shift_for(1, "2026-12-14")["start"] == 360
    chieu = [s for s in hr.list_shifts() if s["name"] == "Ca chiều"][0]
    hr.set_override(1, "2026-12-15", chieu["id"])
    assert hr.shift_for(1, "2026-12-15")["name"] == "Ca chiều"
    hr.set_override(1, "2026-12-15", None)
    assert hr.shift_for(1, "2026-12-15")["name"] == "Ca sáng"


def test_late_is_measured_against_own_shift(env):
    db, hr, att = env
    sang = [s for s in hr.list_shifts() if s["name"] == "Ca sáng"][0]  # 06:00, grace 5
    db.update_employee(1, {"shift_id": sang["id"]})
    r = att.record(1, datetime(2026, 12, 14, 6, 20))
    assert r["status"] == "LATE" and r["minutes_off"] == 20 and r["shift"].startswith("Ca sáng")
    r2 = att.record(2, datetime(2026, 12, 14, 7, 55))  # NV2 theo giờ chung 08:00
    assert r2["status"] == "ON_TIME"


def test_shift_validation(env):
    _, hr, _ = env
    # Hỗ trợ ca qua đêm (22:00 -> 06:00)
    night = hr.create_shift("Ca đêm phụ", "22:00", "06:00", 10)
    assert night["overnight"] is True
    with pytest.raises(HRError):
        hr.create_shift("Không phút", "08:00", "08:00")
    with pytest.raises(HRError):
        hr.create_shift("Sai", "8h", "17h")
    with pytest.raises(HRError):
        hr.create_shift("Ca sáng", "06:00", "14:00")  # trùng tên


def test_leave_lifecycle_and_balance(env):
    _, hr, _ = env
    lv = hr.create_leave(1, "ANNUAL", "2026-12-14", "2026-12-18", "Về quê")
    assert lv["days"] == 5 and lv["status"] == "PENDING"
    assert hr.balance(1, 2026)["pending"] == 5
    with pytest.raises(HRError) as e:
        hr.create_leave(1, "SICK", "2026-12-16", "2026-12-16")
    assert e.value.status == 409  # trùng ngày
    hr.decide_leave(lv["id"], True, approver_id=1)
    b = hr.balance(1, 2026)
    assert b["used"] == 5 and b["remaining"] == 7
    assert hr.leave_on(1, "2026-12-15")["type"] == "ANNUAL"
    with pytest.raises(HRError):
        hr.decide_leave(lv["id"], False, approver_id=1)  # đã xử lý


def test_leave_rules(env):
    _, hr, _ = env
    with pytest.raises(HRError):
        hr.create_leave(1, "ANNUAL", "2026-12-19", "2026-12-20")  # toàn cuối tuần
    with pytest.raises(HRError):
        hr.create_leave(1, "ANNUAL", "2026-12-20", "2026-12-14")  # ngược ngày
    with pytest.raises(HRError):
        hr.create_leave(1, "ANNUAL", "2026-01-01", "2026-01-30")  # 22 ngày > 12
    with pytest.raises(HRError):
        hr.create_leave(1, "XYZ", "2026-12-14", "2026-12-14")
    lv = hr.create_leave(2, "PERSONAL", "2026-12-21", "2026-12-21")
    assert hr.cancel_leave(lv["id"], 2)["status"] == "CANCELLED"
    with pytest.raises(HRError):
        hr.cancel_leave(lv["id"], 2)


def test_daily_summary_counts_leave_not_absent(env):
    _, hr, att = env
    lv = hr.create_leave(2, "SICK", "2026-12-14", "2026-12-14")
    hr.decide_leave(lv["id"], True, 1)
    att.record(1, datetime(2026, 12, 14, 8, 0))
    s = att.daily_summary("2026-12-14")
    assert s["present"] == 1 and s["on_leave"] == 1 and s["absent"] == 0


def test_payroll_formula(env):
    _, hr, att = env
    # Tháng 12/2026 có 23 ngày làm việc. NV1: đi 3 ngày (1 ngày muộn 20'), 2 ngày phép năm.
    att.record(1, datetime(2026, 12, 1, 8, 20))
    att.record(1, datetime(2026, 12, 2, 7, 58))
    att.record(1, datetime(2026, 12, 3, 8, 0))
    lv = hr.create_leave(1, "ANNUAL", "2026-12-07", "2026-12-08")
    hr.decide_leave(lv["id"], True, 1)
    p = {r["code"]: r for r in hr.payroll("2026-12", today=date(2026, 12, 31))}["NV1"]
    assert p["standard_days"] == 23 and p["days_present"] == 3 and p["paid_leave"] == 2
    assert p["late_minutes"] == 20 and p["late_penalty"] == 20_000
    assert p["absent"] == 23 - 3 - 2
    expected = round((22_000_000 / 23 * 5 + 1_000_000 - 20_000) / 1000) * 1000
    assert p["net_salary"] == expected
