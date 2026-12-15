"""Nghiệp vụ quản lý nhân viên: phòng ban, ca làm việc, nghỉ phép, bảng lương."""
from __future__ import annotations

import calendar
import os
from datetime import date, datetime, timedelta

from .db import Database, now_iso

LEAVE_TYPES = {"ANNUAL": "Phép năm", "SICK": "Ốm", "PERSONAL": "Việc riêng (không lương)", "UNPAID": "Không lương"}
PAID_LEAVE = {"ANNUAL", "SICK"}
DEFAULT_SHIFTS = [("Hành chính", "08:00", "17:00", 10), ("Ca sáng", "06:00", "14:00", 5),
                  ("Ca chiều", "14:00", "22:00", 5)]


class HRError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status, self.detail = status, detail


def hhmm_to_min(s: str) -> int:
    h, m = s.split(":")
    if not (0 <= int(h) < 24 and 0 <= int(m) < 60):
        raise ValueError(s)
    return int(h) * 60 + int(m)


def weekdays_between(d1: date, d2: date) -> list[date]:
    """Các ngày làm việc (thứ 2 - thứ 6) trong [d1, d2]."""
    out, d = [], d1
    while d <= d2:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def month_range(month: str) -> tuple[date, date]:
    y, m = map(int, month.split("-"))
    return date(y, m, 1), date(y, m, calendar.monthrange(y, m)[1])


class HRService:
    def __init__(self, db: Database, default_shift: tuple[int, int, int]):
        self.db = db
        self.default_shift = default_shift  # (start_min, end_min, grace)
        self.late_penalty = int(os.environ.get("FA_LATE_PENALTY", "1000"))  # VND / phút muộn

    # ================= phòng ban =================
    def list_departments(self) -> list[dict]:
        return self.db.rows(
            "SELECT d.*, m.name AS manager_name, "
            "(SELECT COUNT(*) FROM employees e WHERE e.department=d.name AND e.active=1) AS headcount "
            "FROM departments d LEFT JOIN employees m ON m.id=d.manager_id ORDER BY d.name")

    def upsert_department(self, name: str, manager_id: int | None = None) -> dict:
        name = name.strip()
        if not name:
            raise HRError(422, "Tên phòng ban không được trống")
        if self.db.row("SELECT id FROM departments WHERE name=?", (name,)):
            self.db.q("UPDATE departments SET manager_id=? WHERE name=?", (manager_id, name))
        else:
            self.db.q("INSERT INTO departments(name, manager_id) VALUES (?,?)", (name, manager_id))
        return self.db.row("SELECT * FROM departments WHERE name=?", (name,))

    def sync_departments(self) -> None:
        """Tạo phòng ban cho các tên đã gõ ở hồ sơ nhân viên (dữ liệu v1)."""
        for r in self.db.rows("SELECT DISTINCT department FROM employees WHERE department <> ''"):
            if not self.db.row("SELECT id FROM departments WHERE name=?", (r["department"],)):
                self.db.q("INSERT INTO departments(name) VALUES (?)", (r["department"],))

    # ================= ca làm việc =================
    def ensure_default_shifts(self) -> None:
        if not self.db.row("SELECT id FROM shifts"):
            for n, s, e, g in DEFAULT_SHIFTS:
                self.db.q("INSERT INTO shifts(name,start,end,grace) VALUES (?,?,?,?)", (n, s, e, g))

    def list_shifts(self) -> list[dict]:
        return self.db.rows("SELECT s.*, (SELECT COUNT(*) FROM employees e WHERE e.shift_id=s.id AND e.active=1) "
                            "AS employees FROM shifts s ORDER BY start")

    def _validate_shift(self, start: str, end: str, grace: int) -> None:
        try:
            a, b = hhmm_to_min(start), hhmm_to_min(end)
        except (ValueError, AttributeError):
            raise HRError(422, "Giờ phải có dạng HH:MM") from None
        if b <= a:
            raise HRError(422, "Giờ kết thúc phải sau giờ bắt đầu (chưa hỗ trợ ca qua đêm)")
        if not 0 <= grace <= 120:
            raise HRError(422, "Thời gian ân hạn từ 0 đến 120 phút")

    def create_shift(self, name: str, start: str, end: str, grace: int = 10) -> dict:
        self._validate_shift(start, end, grace)
        if self.db.row("SELECT id FROM shifts WHERE name=?", (name,)):
            raise HRError(409, "Tên ca đã tồn tại")
        cur = self.db.q("INSERT INTO shifts(name,start,end,grace) VALUES (?,?,?,?)", (name, start, end, grace))
        return self.db.row("SELECT * FROM shifts WHERE id=?", (cur.lastrowid,))

    def update_shift(self, shift_id: int, name: str, start: str, end: str, grace: int) -> dict:
        self._validate_shift(start, end, grace)
        if not self.db.row("SELECT id FROM shifts WHERE id=?", (shift_id,)):
            raise HRError(404, "Không tìm thấy ca")
        self.db.q("UPDATE shifts SET name=?, start=?, end=?, grace=? WHERE id=?", (name, start, end, grace, shift_id))
        return self.db.row("SELECT * FROM shifts WHERE id=?", (shift_id,))

    def delete_shift(self, shift_id: int) -> None:
        self.db.q("UPDATE employees SET shift_id=NULL WHERE shift_id=?", (shift_id,))
        self.db.q("DELETE FROM shifts WHERE id=?", (shift_id,))

    def set_override(self, emp_id: int, day: str, shift_id: int | None) -> None:
        if shift_id is None:
            self.db.q("DELETE FROM shift_overrides WHERE employee_id=? AND day=?", (emp_id, day))
        else:
            self.db.q("INSERT INTO shift_overrides(employee_id,day,shift_id) VALUES (?,?,?) "
                      "ON CONFLICT(employee_id,day) DO UPDATE SET shift_id=excluded.shift_id", (emp_id, day, shift_id))

    def shift_for(self, emp_id: int, day: str) -> dict:
        """Ca áp dụng cho 1 người 1 ngày: đổi ca riêng > ca mặc định của người đó > giờ chung của công ty."""
        r = self.db.row("SELECT s.* FROM shift_overrides o JOIN shifts s ON s.id=o.shift_id "
                        "WHERE o.employee_id=? AND o.day=?", (emp_id, day))
        if not r:
            r = self.db.row("SELECT s.* FROM employees e JOIN shifts s ON s.id=e.shift_id WHERE e.id=?", (emp_id,))
        if r:
            return {"id": r["id"], "name": r["name"], "start": hhmm_to_min(r["start"]), "end": hhmm_to_min(r["end"]),
                    "grace": r["grace"], "label": f"{r['name']} {r['start']}–{r['end']}"}
        s, e, g = self.default_shift
        return {"id": None, "name": "Mặc định", "start": s, "end": e, "grace": g,
                "label": f"Mặc định {s // 60:02d}:{s % 60:02d}–{e // 60:02d}:{e % 60:02d}"}

    def schedule(self, day_from: str, days: int, emp_ids: list[int]) -> list[dict]:
        d0 = date.fromisoformat(day_from)
        out = []
        for emp_id in emp_ids:
            row = {"employee_id": emp_id, "days": []}
            for i in range(days):
                d = (d0 + timedelta(days=i)).isoformat()
                sh = self.shift_for(emp_id, d)
                leave = self.leave_on(emp_id, d)
                ov = self.db.row("SELECT 1 FROM shift_overrides WHERE employee_id=? AND day=?", (emp_id, d))
                row["days"].append({"day": d, "shift": sh["label"], "shift_id": sh["id"],
                                    "leave": leave["type"] if leave else None,
                                    "weekend": (d0 + timedelta(days=i)).weekday() >= 5, "override": bool(ov)})
            out.append(row)
        return out

    # ================= nghỉ phép =================
    def leave_on(self, emp_id: int, day: str) -> dict | None:
        return self.db.row("SELECT * FROM leave_requests WHERE employee_id=? AND status='APPROVED' "
                           "AND day_from<=? AND day_to>=?", (emp_id, day, day))

    def balance(self, emp_id: int, year: int | None = None) -> dict:
        year = year or date.today().year
        emp = self.db.row("SELECT annual_leave_days FROM employees WHERE id=?", (emp_id,))
        quota = float(emp["annual_leave_days"] if emp and emp["annual_leave_days"] is not None else 12)
        used = self.db.row("SELECT COALESCE(SUM(days),0) AS d FROM leave_requests WHERE employee_id=? AND type='ANNUAL' "
                           "AND status='APPROVED' AND substr(day_from,1,4)=?", (emp_id, str(year)))["d"]
        pending = self.db.row("SELECT COALESCE(SUM(days),0) AS d FROM leave_requests WHERE employee_id=? "
                              "AND type='ANNUAL' AND status='PENDING' AND substr(day_from,1,4)=?",
                              (emp_id, str(year)))["d"]
        return {"year": year, "quota": quota, "used": used, "pending": pending, "remaining": quota - used}

    def create_leave(self, emp_id: int, ltype: str, day_from: str, day_to: str, reason: str = "") -> dict:
        if ltype not in LEAVE_TYPES:
            raise HRError(422, f"Loại nghỉ phải là một trong {list(LEAVE_TYPES)}")
        try:
            d1, d2 = date.fromisoformat(day_from), date.fromisoformat(day_to)
        except ValueError:
            raise HRError(422, "Ngày phải có dạng YYYY-MM-DD") from None
        if d2 < d1:
            raise HRError(422, "Ngày kết thúc phải từ ngày bắt đầu trở đi")
        days = len(weekdays_between(d1, d2))
        if days == 0:
            raise HRError(422, "Khoảng ngày này toàn thứ 7, chủ nhật")
        if self.db.row("SELECT id FROM leave_requests WHERE employee_id=? AND status IN ('PENDING','APPROVED') "
                       "AND day_from<=? AND day_to>=?", (emp_id, day_to, day_from)):
            raise HRError(409, "Trùng với một đơn nghỉ khác")
        if ltype == "ANNUAL":
            b = self.balance(emp_id, d1.year)
            if b["remaining"] - b["pending"] < days:
                raise HRError(422, f"Không đủ phép năm: còn {b['remaining'] - b['pending']:g} ngày, xin {days} ngày")
        cur = self.db.q("INSERT INTO leave_requests(employee_id,type,day_from,day_to,days,reason,created_at) "
                        "VALUES (?,?,?,?,?,?,?)", (emp_id, ltype, day_from, day_to, days, reason, now_iso()))
        return self.get_leave(cur.lastrowid)

    def get_leave(self, leave_id: int) -> dict | None:
        return self.db.row("SELECT l.*, e.name, e.code, e.department FROM leave_requests l "
                           "JOIN employees e ON e.id=l.employee_id WHERE l.id=?", (leave_id,))

    def list_leaves(self, status: str | None = None, employee_id: int | None = None,
                    department: str | None = None) -> list[dict]:
        sql = ("SELECT l.*, e.name, e.code, e.department FROM leave_requests l "
               "JOIN employees e ON e.id=l.employee_id WHERE 1=1")
        p: list = []
        if status:
            sql += " AND l.status=?"; p.append(status)
        if employee_id:
            sql += " AND l.employee_id=?"; p.append(employee_id)
        if department:
            sql += " AND e.department=?"; p.append(department)
        return self.db.rows(sql + " ORDER BY l.created_at DESC, l.id DESC", p)

    def decide_leave(self, leave_id: int, approve: bool, approver_id: int, note: str = "") -> dict:
        lv = self.get_leave(leave_id)
        if not lv:
            raise HRError(404, "Không tìm thấy đơn")
        if lv["status"] != "PENDING":
            raise HRError(409, "Đơn đã được xử lý")
        self.db.q("UPDATE leave_requests SET status=?, approver_id=?, note=?, decided_at=? WHERE id=?",
                  ("APPROVED" if approve else "REJECTED", approver_id, note, now_iso(), leave_id))
        return self.get_leave(leave_id)

    def cancel_leave(self, leave_id: int, emp_id: int) -> dict:
        lv = self.get_leave(leave_id)
        if not lv or lv["employee_id"] != emp_id:
            raise HRError(404, "Không tìm thấy đơn")
        if lv["status"] != "PENDING":
            raise HRError(409, "Chỉ huỷ được đơn đang chờ duyệt")
        self.db.q("UPDATE leave_requests SET status='CANCELLED', decided_at=? WHERE id=?", (now_iso(), leave_id))
        return self.get_leave(leave_id)

    def create_manual_leave(self, emp_id: int, ltype: str, day_from: str, day_to: str,
                            reason: str = "", approver_id: int = 1) -> dict:
        """Admin ghi nhận trực tiếp buổi/ngày nghỉ có phép (tự động APPROVED)."""
        if ltype not in LEAVE_TYPES:
            raise HRError(422, f"Loại nghỉ phải là một trong {list(LEAVE_TYPES)}")
        if not self.db.get_employee(emp_id):
            raise HRError(404, "Không tìm thấy nhân viên")
        try:
            d1, d2 = date.fromisoformat(day_from), date.fromisoformat(day_to)
        except ValueError:
            raise HRError(422, "Ngày phải có dạng YYYY-MM-DD") from None
        if d2 < d1:
            raise HRError(422, "Ngày kết thúc phải từ ngày bắt đầu trở đi")
        if self.db.row("SELECT id FROM leave_requests WHERE employee_id=? AND status='APPROVED' "
                       "AND day_from<=? AND day_to>=?", (emp_id, day_to, day_from)):
            raise HRError(409, "Nhân viên đã có ngày nghỉ phép trùng trong khoảng này")
        days = len(weekdays_between(d1, d2)) or ((d2 - d1).days + 1)
        now = now_iso()
        cur = self.db.q(
            "INSERT INTO leave_requests(employee_id,type,day_from,day_to,days,reason,status,approver_id,created_at,decided_at) "
            "VALUES (?,?,?,?,?,?,'APPROVED',?,?,?)",
            (emp_id, ltype, day_from, day_to, days, reason, approver_id, now, now),
        )
        return self.get_leave(cur.lastrowid)

    def delete_leave(self, leave_id: int) -> bool:
        return self.db.delete_leave(leave_id)

    def leave_days_in(self, emp_id: int, d1: date, d2: date) -> dict[str, str]:
        """{ngày: loại} các ngày làm việc nghỉ có duyệt trong [d1, d2]."""
        out: dict[str, str] = {}
        for lv in self.db.rows("SELECT * FROM leave_requests WHERE employee_id=? AND status='APPROVED' "
                               "AND day_from<=? AND day_to>=?", (emp_id, d2.isoformat(), d1.isoformat())):
            a = max(d1, date.fromisoformat(lv["day_from"]))
            b = min(d2, date.fromisoformat(lv["day_to"]))
            for d in weekdays_between(a, b):
                out[d.isoformat()] = lv["type"]
        return out

    # ================= bảng lương =================
    def payroll(self, month: str, today: date | None = None, employee_id: int | None = None,
                department: str | None = None) -> list[dict]:
        """Lương tháng = lương ngày × (ngày công + phép có lương) + phụ cấp − phạt đi muộn.
        Lương ngày = lương cơ bản / số ngày làm việc chuẩn của tháng (thứ 2 - thứ 6)."""
        d1, d2 = month_range(month)
        today = today or date.today()
        standard = len(weekdays_between(d1, d2))
        upto = min(d2, today)  # tháng đang chạy: chỉ tính vắng tới hôm nay
        sql, p = "SELECT * FROM employees WHERE active=1", []
        if employee_id:
            sql += " AND id=?"; p.append(employee_id)
        if department:
            sql += " AND department=?"; p.append(department)
        out = []
        for e in self.db.rows(sql + " ORDER BY code", p):
            att = self.db.rows("SELECT day, status, minutes_off FROM attendance WHERE employee_id=? AND kind='IN' "
                               "AND day>=? AND day<=?", (e["id"], d1.isoformat(), d2.isoformat()))
            present = {a["day"] for a in att}
            late_min = sum(a["minutes_off"] for a in att if a["status"] == "LATE")
            leaves = self.leave_days_in(e["id"], d1, d2)
            paid_leave = sum(1 for d, t in leaves.items() if t in PAID_LEAVE and d not in present)
            unpaid_leave = sum(1 for d, t in leaves.items() if t not in PAID_LEAVE and d not in present)
            worked_days = [d for d in weekdays_between(d1, upto)] if upto >= d1 else []
            absent = sum(1 for d in worked_days if d.isoformat() not in present and d.isoformat() not in leaves)
            base = int(e["base_salary"] or 0)
            daily = base / standard if standard else 0
            gross = daily * (len(present) + paid_leave) + int(e["allowance"] or 0)
            penalty = late_min * self.late_penalty
            net = max(0, round((gross - penalty) / 1000) * 1000)
            out.append({"employee_id": e["id"], "code": e["code"], "name": e["name"], "department": e["department"],
                        "standard_days": standard, "days_present": len(present), "paid_leave": paid_leave,
                        "unpaid_leave": unpaid_leave, "absent": absent, "late_minutes": late_min,
                        "base_salary": base, "allowance": int(e["allowance"] or 0), "daily_rate": round(daily),
                        "late_penalty": penalty, "net_salary": net})
        return out


def today_iso() -> str:
    return datetime.now().date().isoformat()
