"""Tầng dữ liệu: SQLite (không cần cài DB server, phù hợp demo & thiết bị biên)."""
from __future__ import annotations

import sqlite3
import threading
from datetime import datetime
from pathlib import Path

import numpy as np

SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    department TEXT DEFAULT '',
    position TEXT DEFAULT '',
    email TEXT DEFAULT '',
    phone TEXT DEFAULT '',
    active INTEGER DEFAULT 1,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS face_embeddings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    vector BLOB NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    ts TEXT NOT NULL,
    day TEXT NOT NULL,
    kind TEXT NOT NULL,          -- IN | OUT
    status TEXT NOT NULL,        -- ON_TIME | LATE | EARLY_LEAVE | NORMAL_OUT
    minutes_off INTEGER DEFAULT 0,
    device_id TEXT DEFAULT '',
    score REAL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_att_day ON attendance(day);
CREATE TABLE IF NOT EXISTS devices (
    id TEXT PRIMARY KEY,
    name TEXT DEFAULT '',
    last_seen TEXT,
    frames INTEGER DEFAULT 0
);
-- ===== Phân hệ quản lý nhân viên (v2) =====
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    manager_id INTEGER REFERENCES employees(id) ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS shifts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    start TEXT NOT NULL,          -- HH:MM
    end TEXT NOT NULL,            -- HH:MM
    grace INTEGER DEFAULT 10
);
CREATE TABLE IF NOT EXISTS shift_overrides (
    employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    day TEXT NOT NULL,
    shift_id INTEGER NOT NULL REFERENCES shifts(id) ON DELETE CASCADE,
    PRIMARY KEY (employee_id, day)
);
CREATE TABLE IF NOT EXISTS leave_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    type TEXT NOT NULL,           -- ANNUAL | SICK | PERSONAL | UNPAID
    day_from TEXT NOT NULL,
    day_to TEXT NOT NULL,
    days REAL NOT NULL,
    reason TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'PENDING',  -- PENDING | APPROVED | REJECTED | CANCELLED
    approver_id INTEGER,
    note TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    decided_at TEXT
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,           -- ADMIN
    display_name TEXT DEFAULT '',
    employee_id INTEGER REFERENCES employees(id) ON DELETE CASCADE,
    active INTEGER DEFAULT 1,
    must_change INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS zones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    device_id TEXT DEFAULT '',    -- trạm nhân viên gắn ở cửa này
    camera_id TEXT DEFAULT '',    -- ESP32-CAM dùng để xác thực khuôn mặt
    require_face INTEGER DEFAULT 0,
    require_pin INTEGER DEFAULT 0,
    only_in_shift INTEGER DEFAULT 0,
    is_entrance INTEGER DEFAULT 0, -- quẹt thẻ ở đây = chấm công
    all_staff INTEGER DEFAULT 0   -- mọi nhân viên đang làm đều được vào
);
CREATE TABLE IF NOT EXISTS zone_permissions (
    zone_id INTEGER NOT NULL REFERENCES zones(id) ON DELETE CASCADE,
    employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    PRIMARY KEY (zone_id, employee_id)
);
CREATE TABLE IF NOT EXISTS access_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    zone_id INTEGER,
    employee_id INTEGER,
    uid TEXT DEFAULT '',
    method TEXT DEFAULT '',       -- RFID | RFID+FACE | RFID+PIN | DOOR
    result TEXT NOT NULL,         -- GRANTED | DENIED | NEED_FACE | NEED_PIN | FORCED | CLOSED
    reason TEXT DEFAULT '',
    device_id TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_access_ts ON access_logs(ts);
"""

# Cột thêm cho bảng employees (CSDL cũ được nâng cấp tự động bằng ALTER TABLE)
EMP_V2_COLUMNS = {
    "hire_date": "TEXT DEFAULT ''",
    "contract_type": "TEXT DEFAULT 'OFFICIAL'",   # PROBATION | OFFICIAL | PART_TIME | RESIGNED
    "base_salary": "INTEGER DEFAULT 0",            # VND / tháng
    "allowance": "INTEGER DEFAULT 0",              # VND / tháng
    "rfid_uid": "TEXT DEFAULT ''",
    "pin_hash": "TEXT DEFAULT ''",
    "annual_leave_days": "REAL DEFAULT 12",
    "shift_id": "INTEGER",
}

EMP_FIELDS = ("code", "name", "department", "position", "email", "phone", "active",
              "hire_date", "contract_type", "base_salary", "allowance", "rfid_uid", "annual_leave_days", "shift_id")
EMP_DEFAULTS = {"active": 1, "contract_type": "OFFICIAL", "base_salary": 0, "allowance": 0,
                "annual_leave_days": 12, "shift_id": None}


def normalize_uid(uid: str) -> str:
    """'1:2:3:4', '01-02-03-04', '01020304', 'c0 ff ee 99' -> '01:02:03:04' (chữ hoa)."""
    text = str(uid or "").strip()
    if not text:
        return ""
    for sep in "-. ":
        text = text.replace(sep, ":")
    if ":" in text:
        parts = [p for p in text.split(":") if p]
        return ":".join(p.upper().zfill(2) for p in parts)
    raw = "".join(ch for ch in text if ch.isalnum()).upper()
    if len(raw) % 2:
        raw = "0" + raw
    return ":".join(raw[i:i + 2] for i in range(0, len(raw), 2))


def clean_employee(d: dict | None) -> dict | None:
    """Không bao giờ trả mã băm PIN ra API."""
    if d is None:
        return None
    d = dict(d)
    d["has_pin"] = bool(d.pop("pin_hash", ""))
    return d


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


class Database:
    def __init__(self, path: str):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.executescript(SCHEMA)
        self._migrate()
        self._lock = threading.Lock()

    def _migrate(self):
        """Nâng cấp CSDL v1 -> v2 mà không mất dữ liệu cũ."""
        cols = {r[1] for r in self._conn.execute("PRAGMA table_info(employees)")}
        for name, ddl in EMP_V2_COLUMNS.items():
            if name not in cols:
                self._conn.execute(f"ALTER TABLE employees ADD COLUMN {name} {ddl}")
        self._conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_emp_rfid ON employees(rfid_uid) "
                           "WHERE rfid_uid IS NOT NULL AND rfid_uid <> ''")
        ucols = {r[1] for r in self._conn.execute("PRAGMA table_info(users)")}
        if "display_name" not in ucols:
            self._conn.execute("ALTER TABLE users ADD COLUMN display_name TEXT DEFAULT ''")
        self._conn.commit()

    def q(self, sql, params=()):
        """Truy vấn dùng chung cho các service khác (hr, access, auth)."""
        return self._q(sql, params)

    def rows(self, sql, params=()) -> list[dict]:
        return [dict(r) for r in self._q(sql, params).fetchall()]

    def row(self, sql, params=()) -> dict | None:
        r = self._q(sql, params).fetchone()
        return dict(r) if r else None

    def _q(self, sql, params=()):
        with self._lock:
            cur = self._conn.execute(sql, params)
            self._conn.commit()
            return cur

    # ---------- nhân viên ----------
    def create_employee(self, data: dict) -> dict:
        vals = {k: data.get(k, EMP_DEFAULTS.get(k, "")) for k in EMP_FIELDS}
        if vals["rfid_uid"]:
            vals["rfid_uid"] = normalize_uid(vals["rfid_uid"])
        cols = ",".join(EMP_FIELDS)
        cur = self._q(
            f"INSERT INTO employees({cols},created_at) VALUES ({','.join('?' * len(EMP_FIELDS))},?)",
            (*[vals[k] for k in EMP_FIELDS], now_iso()))
        return self.get_employee(cur.lastrowid)

    def get_employee(self, emp_id: int) -> dict | None:
        r = self._q(
            "SELECT e.*, (SELECT COUNT(*) FROM face_embeddings f WHERE f.employee_id=e.id) AS faces "
            "FROM employees e WHERE e.id=?", (emp_id,)).fetchone()
        return clean_employee(dict(r)) if r else None

    def get_employee_by_code(self, code: str) -> dict | None:
        r = self._q("SELECT id FROM employees WHERE code=?", (code,)).fetchone()
        return self.get_employee(r["id"]) if r else None

    def list_employees(self, q: str = "") -> list[dict]:
        like = f"%{q}%"
        rows = self._q(
            "SELECT e.*, (SELECT COUNT(*) FROM face_embeddings f WHERE f.employee_id=e.id) AS faces "
            "FROM employees e WHERE e.name LIKE ? OR e.code LIKE ? OR e.department LIKE ? ORDER BY e.id",
            (like, like, like)).fetchall()
        return [clean_employee(dict(r)) for r in rows]

    def update_employee(self, emp_id: int, data: dict) -> dict | None:
        sets = [(k, data[k]) for k in EMP_FIELDS if k in data and data[k] is not None]
        sets = [(k, normalize_uid(v) if k == "rfid_uid" else v) for k, v in sets]
        if sets:
            self._q(f"UPDATE employees SET {', '.join(k + '=?' for k, _ in sets)} WHERE id=?",
                    (*[v for _, v in sets], emp_id))
        return self.get_employee(emp_id)

    def delete_employee(self, emp_id: int) -> bool:
        return self._q("DELETE FROM employees WHERE id=?", (emp_id,)).rowcount > 0

    # ---------- khuôn mặt ----------
    def add_embedding(self, emp_id: int, vec: np.ndarray) -> int:
        blob = np.asarray(vec, dtype=np.float32).tobytes()
        return self._q("INSERT INTO face_embeddings(employee_id,vector,created_at) VALUES (?,?,?)",
                       (emp_id, blob, now_iso())).lastrowid

    def clear_embeddings(self, emp_id: int) -> int:
        return self._q("DELETE FROM face_embeddings WHERE employee_id=?", (emp_id,)).rowcount

    def all_embeddings(self) -> list[tuple[int, np.ndarray]]:
        rows = self._q("SELECT f.employee_id, f.vector FROM face_embeddings f "
                       "JOIN employees e ON e.id=f.employee_id WHERE e.active=1").fetchall()
        return [(r["employee_id"], np.frombuffer(r["vector"], dtype=np.float32)) for r in rows]

    # ---------- chấm công ----------
    def add_attendance(self, rec: dict) -> dict:
        cur = self._q(
            "INSERT INTO attendance(employee_id,ts,day,kind,status,minutes_off,device_id,score) VALUES (?,?,?,?,?,?,?,?)",
            (rec["employee_id"], rec["ts"], rec["day"], rec["kind"], rec["status"],
             rec.get("minutes_off", 0), rec.get("device_id", ""), rec.get("score", 0.0)))
        return self.get_attendance(cur.lastrowid)

    def get_attendance(self, att_id: int) -> dict | None:
        r = self._q("SELECT a.*, e.name, e.code, e.department FROM attendance a JOIN employees e ON e.id=a.employee_id "
                    "WHERE a.id=?", (att_id,)).fetchone()
        return dict(r) if r else None

    def last_attendance(self, emp_id: int, day: str | None = None) -> dict | None:
        if day:
            r = self._q("SELECT * FROM attendance WHERE employee_id=? AND day=? ORDER BY ts DESC, id DESC LIMIT 1",
                        (emp_id, day)).fetchone()
        else:
            r = self._q("SELECT * FROM attendance WHERE employee_id=? ORDER BY ts DESC, id DESC LIMIT 1",
                        (emp_id,)).fetchone()
        return dict(r) if r else None

    def list_attendance(self, day_from: str | None = None, day_to: str | None = None,
                        employee_id: int | None = None, limit: int = 500) -> list[dict]:
        sql = ("SELECT a.*, e.name, e.code, e.department FROM attendance a "
               "JOIN employees e ON e.id=a.employee_id WHERE 1=1")
        p: list = []
        if day_from:
            sql += " AND a.day>=?"; p.append(day_from)
        if day_to:
            sql += " AND a.day<=?"; p.append(day_to)
        if employee_id:
            sql += " AND a.employee_id=?"; p.append(employee_id)
        sql += " ORDER BY a.ts DESC, a.id DESC LIMIT ?"; p.append(limit)
        return [dict(r) for r in self._q(sql, p).fetchall()]

    def delete_attendance(self, att_id: int) -> bool:
        return self._q("DELETE FROM attendance WHERE id=?", (att_id,)).rowcount > 0

    def delete_leave(self, leave_id: int) -> bool:
        return self._q("DELETE FROM leave_requests WHERE id=?", (leave_id,)).rowcount > 0

    # ---------- thiết bị ----------
    def touch_device(self, dev_id: str, name: str = "") -> None:
        self._q("INSERT INTO devices(id,name,last_seen,frames) VALUES (?,?,?,1) "
                "ON CONFLICT(id) DO UPDATE SET last_seen=excluded.last_seen, frames=frames+1",
                (dev_id, name or dev_id, now_iso()))

    def list_devices(self) -> list[dict]:
        return [dict(r) for r in self._q("SELECT * FROM devices ORDER BY id").fetchall()]
