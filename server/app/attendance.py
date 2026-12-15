"""Nghiệp vụ chấm công: quyết định VÀO/RA, chống chấm trùng, phân loại đúng giờ/muộn/về sớm.

Luật phân loại dùng module mã máy att_codec (attcodec.classify) để server và
firmware dùng chung một logic.
"""
from __future__ import annotations

from datetime import datetime

from . import attcodec
from .db import Database


class AttendanceService:
    def __init__(self, db: Database, shift_start: int, shift_end: int, grace: int, cooldown_s: int,
                 shift_resolver=None, leave_resolver=None):
        self.db = db
        self.shift_start, self.shift_end = shift_start, shift_end
        self.grace, self.cooldown_s = grace, cooldown_s
        # v2: ca riêng của từng người (hr.HRService.shift_for) và ngày nghỉ có duyệt (hr.HRService.leave_on)
        self.shift_resolver = shift_resolver
        self.leave_resolver = leave_resolver

    def shift_of(self, emp_id: int, day: str) -> tuple[int, int, int, str]:
        if self.shift_resolver:
            s = self.shift_resolver(emp_id, day)
            return s["start"], s["end"], s["grace"], s["label"]
        return self.shift_start, self.shift_end, self.grace, "Mặc định"

    def decide_kind(self, emp_id: int, now: datetime) -> str | None:
        """Lần đầu trong ngày = IN, các lần sau = OUT. Trả None nếu trong thời gian chờ (chống trùng)."""
        day = now.date().isoformat()
        last = self.db.last_attendance(emp_id, day)
        if last is None:
            return "IN"
        delta = (now - datetime.fromisoformat(last["ts"])).total_seconds()
        if delta < self.cooldown_s:
            return None
        return "OUT"

    def record(self, emp_id: int, now: datetime | None = None, device_id: str = "", score: float = 0.0) -> dict:
        now = (now or datetime.now()).replace(microsecond=0)
        kind = self.decide_kind(emp_id, now)
        if kind is None:
            last = self.db.last_attendance(emp_id, now.date().isoformat())
            rec = self.db.get_attendance(last["id"])
            rec["duplicate"] = True
            return rec
        minute = now.hour * 60 + now.minute
        start, end, grace, label = self.shift_of(emp_id, now.date().isoformat())
        st, off = attcodec.classify(minute, kind == "IN", start, end, grace)
        rec = self.db.add_attendance({
            "employee_id": emp_id, "ts": now.isoformat(), "day": now.date().isoformat(),
            "kind": kind, "status": attcodec.STATUS_NAMES[st], "minutes_off": off,
            "device_id": device_id, "score": score,
        })
        rec["duplicate"] = False
        rec["shift"] = label
        return rec

    def daily_summary(self, day: str) -> dict:
        emps = [e for e in self.db.list_employees() if e["active"]]
        recs = self.db.list_attendance(day, day, limit=100000)
        ins = {r["employee_id"]: r for r in recs if r["kind"] == "IN"}
        late = sum(1 for r in ins.values() if r["status"] == "LATE")
        on_leave = 0
        if self.leave_resolver:
            on_leave = sum(1 for e in emps if e["id"] not in ins and self.leave_resolver(e["id"], day))
        return {"day": day, "total_employees": len(emps), "present": len(ins),
                "absent": max(len(emps) - len(ins) - on_leave, 0), "late": late, "on_leave": on_leave,
                "on_time": len(ins) - late, "events": len(recs)}

    def monthly_report(self, month: str) -> list[dict]:
        """month = 'YYYY-MM'. Tổng hợp công theo nhân viên."""
        recs = self.db.list_attendance(f"{month}-01", f"{month}-31", limit=1000000)
        out = {}
        for e in self.db.list_employees():
            out[e["id"]] = {"employee_id": e["id"], "code": e["code"], "name": e["name"],
                            "department": e["department"], "days_present": 0, "late_count": 0,
                            "late_minutes": 0, "early_leave_count": 0}
        days = {}
        for r in recs:
            o = out.get(r["employee_id"])
            if not o:
                continue
            if r["kind"] == "IN":
                days.setdefault(r["employee_id"], set()).add(r["day"])
                if r["status"] == "LATE":
                    o["late_count"] += 1
                    o["late_minutes"] += r["minutes_off"]
            elif r["status"] == "EARLY_LEAVE":
                o["early_leave_count"] += 1
        for emp_id, ds in days.items():
            out[emp_id]["days_present"] = len(ds)
        return list(out.values())
