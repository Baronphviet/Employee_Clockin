"""Nghiệp vụ chấm công: đa ca, ca đêm, cửa sổ trước ca 30p, khóa chống nhầm 20p, 1 lần OUT sau ca.

Luật phân loại Đúng giờ/Muộn dùng module mã máy att_codec (attcodec.classify) để server và
firmware dùng chung một logic.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from . import attcodec
from .db import Database
from .hr import shift_bounds

BEFORE_SHIFT_MIN = 30
IN_COOLDOWN_MIN = 20
AFTER_SHIFT_OUT_MIN = 180


class AttendanceService:
    def __init__(
        self,
        db: Database,
        shift_start: int,
        shift_end: int,
        grace: int,
        cooldown_s: int,
        shift_resolver=None,
        leave_resolver=None,
        shifts_resolver=None,
    ):
        self.db = db
        self.shift_start, self.shift_end = shift_start, shift_end
        self.grace, self.cooldown_s = grace, cooldown_s
        self.shift_resolver = shift_resolver
        self.leave_resolver = leave_resolver
        self.shifts_resolver = shifts_resolver

    def _default_shift_dict(self) -> dict:
        s, e, g = self.shift_start, self.shift_end, self.grace
        overnight = e < s
        return {
            "id": None,
            "name": "Mặc định",
            "start": s,
            "end": e,
            "grace": g,
            "overnight": overnight,
            "label": f"Mặc định {s // 60:02d}:{s % 60:02d}–{e // 60:02d}:{e % 60:02d}" + (" (+1)" if overnight else ""),
        }

    def shifts_of(self, emp_id: int, day: str) -> list[dict]:
        if self.shifts_resolver:
            rows = self.shifts_resolver(emp_id, day)
            if rows:
                return rows
        if self.shift_resolver:
            return [self.shift_resolver(emp_id, day)]
        return [self._default_shift_dict()]

    def shift_of(self, emp_id: int, day: str) -> tuple[int, int, int, str]:
        s = self.shifts_of(emp_id, day)[0]
        return s["start"], s["end"], s["grace"], s["label"]

    def _candidate_sessions(self, emp_id: int, now: datetime) -> list[dict]:
        d0 = now.date()
        seen: set[tuple[str, int | None]] = set()
        items: list[dict] = []
        for off in (-1, 0, 1):
            d = d0 + timedelta(days=off)
            d_str = d.isoformat()
            for sh in self.shifts_of(emp_id, d_str):
                key = (d_str, sh.get("id"))
                if key in seen:
                    continue
                seen.add(key)
                start_dt, end_dt = shift_bounds(d, sh["start"], sh["end"])
                items.append({
                    "shift_day": d,
                    "day_str": d_str,
                    "shift": sh,
                    "start_dt": start_dt,
                    "end_dt": end_dt,
                })
        items.sort(key=lambda x: (x["start_dt"], x["end_dt"]))
        for idx, it in enumerate(items):
            next_start = items[idx + 1]["start_dt"] if idx + 1 < len(items) else None
            default_out_end = it["end_dt"] + timedelta(minutes=AFTER_SHIFT_OUT_MIN)
            if next_start is not None:
                in_win_next = next_start - timedelta(minutes=BEFORE_SHIFT_MIN)
                it["out_end"] = min(default_out_end, in_win_next) if in_win_next >= it["end_dt"] else default_out_end
            else:
                it["out_end"] = default_out_end
            it["in_start"] = it["start_dt"] - timedelta(minutes=BEFORE_SHIFT_MIN)
        return items

    def decide_kind(self, emp_id: int, now: datetime) -> str | None:
        """Giữ tương thích ngược cho caller đơn giản."""
        day = now.date().isoformat()
        last = self.db.last_attendance(emp_id, day)
        if last is None:
            return "IN"
        delta = (now - datetime.fromisoformat(last["ts"])).total_seconds()
        if delta < max(self.cooldown_s, IN_COOLDOWN_MIN * 60):
            return None
        return "OUT"

    def _rejected(self, reason: str, sh: dict | None = None, duplicate: bool = False, **extra) -> dict:
        out = {
            "id": extra.pop("id", None),
            "recorded": False,
            "duplicate": duplicate,
            "reason": reason,
            "kind": extra.pop("kind", None),
            "status": extra.pop("status", reason.upper()),
            "minutes_off": extra.pop("minutes_off", 0),
            "shift": sh["label"] if sh else "",
            "shift_id": sh.get("id") if sh else None,
        }
        out.update(extra)
        return out

    def record(
        self,
        emp_id: int,
        now: datetime | None = None,
        device_id: str = "",
        score: float = 0.0,
        manual: bool = False,
    ) -> dict:
        now = (now or datetime.now()).replace(microsecond=0)
        sessions = self._candidate_sessions(emp_id, now)

        # Ưu tiên 1: Ca đã có IN nhưng chưa có OUT (đang trong ca hoặc đang trong cửa sổ OUT sau ca)
        for sess in sessions:
            sh = sess["shift"]
            recs = self.db.list_attendance_for_shift(emp_id, sess["day_str"], sh.get("id"))
            ins = [r for r in recs if r["kind"] == "IN"]
            outs = [r for r in recs if r["kind"] == "OUT"]
            if not ins or outs:
                continue
            in_rec = ins[-1]
            in_dt = datetime.fromisoformat(in_rec["ts"])
            if not (in_dt <= now <= sess["out_end"]):
                continue
            elapsed_s = (now - in_dt).total_seconds()
            if not manual and elapsed_s < IN_COOLDOWN_MIN * 60:
                rem_min = max(1, int((IN_COOLDOWN_MIN * 60 - elapsed_s + 59) // 60))
                return self._rejected(
                    "in_cooldown_20m",
                    sh,
                    duplicate=True,
                    id=in_rec["id"],
                    ts=in_rec["ts"],
                    day=in_rec["day"],
                    kind=in_rec["kind"],
                    status=in_rec["status"],
                    minutes_off=in_rec["minutes_off"],
                    remaining_min=rem_min,
                )
            if not manual and now < sess["end_dt"]:
                return self._rejected(
                    "too_early_out",
                    sh,
                    duplicate=True,
                    ts=now.isoformat(),
                    day=sess["day_str"],
                    shift_end=sess["end_dt"].strftime("%H:%M"),
                )
            dur_min = max(1, int((sess["end_dt"] - sess["start_dt"]).total_seconds() // 60))
            rel_min = int((now - sess["start_dt"]).total_seconds() // 60)
            st, off = attcodec.classify(rel_min, False, 0, dur_min, sh["grace"])
            rec = self.db.add_attendance({
                "employee_id": emp_id,
                "ts": now.isoformat(),
                "day": sess["day_str"],
                "kind": "OUT",
                "status": attcodec.STATUS_NAMES[st],
                "minutes_off": off,
                "device_id": device_id,
                "score": score,
                "shift_id": sh.get("id"),
            })
            rec["recorded"] = True
            rec["duplicate"] = False
            rec["shift"] = sh["label"]
            rec["shift_name"] = sh["name"]
            return rec

        # Ưu tiên 2: Ca chưa có IN và thời điểm hiện tại nằm trong [start - 30p, end]
        for sess in sessions:
            sh = sess["shift"]
            recs = self.db.list_attendance_for_shift(emp_id, sess["day_str"], sh.get("id"))
            if recs:
                continue
            if sess["in_start"] <= now <= sess["end_dt"]:
                dur_min = max(1, int((sess["end_dt"] - sess["start_dt"]).total_seconds() // 60))
                rel_min = int((now - sess["start_dt"]).total_seconds() // 60)
                st, off = attcodec.classify(rel_min, True, 0, dur_min, sh["grace"])
                rec = self.db.add_attendance({
                    "employee_id": emp_id,
                    "ts": now.isoformat(),
                    "day": sess["day_str"],
                    "kind": "IN",
                    "status": attcodec.STATUS_NAMES[st],
                    "minutes_off": off,
                    "device_id": device_id,
                    "score": score,
                    "shift_id": sh.get("id"),
                })
                rec["recorded"] = True
                rec["duplicate"] = False
                rec["shift"] = sh["label"]
                rec["shift_name"] = sh["name"]
                return rec

        # Ưu tiên 3: Ca đã chấm đủ cả IN và OUT -> chặn quét OUT lần 2
        for sess in sessions:
            sh = sess["shift"]
            recs = self.db.list_attendance_for_shift(emp_id, sess["day_str"], sh.get("id"))
            ins = [r for r in recs if r["kind"] == "IN"]
            outs = [r for r in recs if r["kind"] == "OUT"]
            if ins and outs and sess["in_start"] <= now <= sess["out_end"]:
                return self._rejected(
                    "already_checked_out",
                    sh,
                    duplicate=True,
                    id=outs[-1]["id"],
                    ts=outs[-1]["ts"],
                    day=sess["day_str"],
                )

        # Dự phòng cho thao tác chấm công thủ công của Admin ở mọi thời điểm
        if manual:
            day_str = now.date().isoformat()
            sh = self.shifts_of(emp_id, day_str)[0]
            start_dt, end_dt = shift_bounds(now.date(), sh["start"], sh["end"])
            recs = self.db.list_attendance_for_shift(emp_id, day_str, sh.get("id"))
            kind = "IN" if not any(r["kind"] == "IN" for r in recs) else "OUT"
            dur_min = max(1, int((end_dt - start_dt).total_seconds() // 60))
            rel_min = int((now - start_dt).total_seconds() // 60)
            st, off = attcodec.classify(rel_min, kind == "IN", 0, dur_min, sh["grace"])
            rec = self.db.add_attendance({
                "employee_id": emp_id,
                "ts": now.isoformat(),
                "day": day_str,
                "kind": kind,
                "status": attcodec.STATUS_NAMES[st],
                "minutes_off": off,
                "device_id": device_id,
                "score": score,
                "shift_id": sh.get("id"),
            })
            rec["recorded"] = True
            rec["duplicate"] = False
            rec["shift"] = sh["label"]
            rec["shift_name"] = sh["name"]
            return rec

        # Ngoài cửa sổ ca cho phép
        upcoming = [s for s in sessions if s["start_dt"] > now]
        nxt = upcoming[0]["shift"]["label"] if upcoming else ""
        return self._rejected("outside_shift_window", None, duplicate=False, next_shift=nxt, ts=now.isoformat())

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
