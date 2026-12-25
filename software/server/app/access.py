"""Kiểm soát ra vào bằng trạm nhân viên (RFID + PIN + khuôn mặt + khoá cửa).

Luồng quẹt thẻ:
  trạm gửi UID -> tìm nhân viên theo thẻ -> còn làm việc? -> có quyền vào khu vực? -> trong giờ ca (nếu bắt buộc)?
  -> cần PIN? -> cần khuôn mặt (ESP32-CAM vừa nhận diện đúng người trong 20 giây)? -> MỞ CỬA
  Khu vực là cửa chính (is_entrance) thì quẹt thẻ hợp lệ = chấm công.
"""
from __future__ import annotations

import time
import unicodedata
from datetime import datetime, timedelta

from .auth import verify_secret
from .db import Database, normalize_uid
from .hr import shift_bounds

FACE_WINDOW_S = 20
UNLOCK_MS = 5000
FORCED_GRACE_S = 10
SHIFT_MARGIN_MIN = 30


def ascii_line(text: str, width: int = 21) -> str:
    """Bỏ dấu tiếng Việt để màn hình LCD 20×4 (font ASCII) hiển thị được, cắt theo độ rộng."""
    text = str(text).replace("đ", "d").replace("Đ", "D")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    return text[:width]


class AccessService:
    def __init__(self, db: Database, hr, att, iot, clock=time.time):
        self.db, self.hr, self.att, self.iot, self.clock = db, hr, att, iot, clock
        self.recent_faces: dict[int, tuple[float, str]] = {}
        self.last_unlock: dict[str, float] = {}
        self.fail_streak: dict[str, list[float]] = {}

    # ================= khu vực & quyền =================
    def list_zones(self) -> list[dict]:
        zs = self.db.rows("SELECT * FROM zones ORDER BY id")
        for z in zs:
            z["employee_ids"] = [r["employee_id"] for r in
                                 self.db.rows("SELECT employee_id FROM zone_permissions WHERE zone_id=?", (z["id"],))]
        return zs

    def get_zone(self, zone_id: int) -> dict | None:
        z = self.db.row("SELECT * FROM zones WHERE id=?", (zone_id,))
        if z:
            z["employee_ids"] = [r["employee_id"] for r in
                                 self.db.rows("SELECT employee_id FROM zone_permissions WHERE zone_id=?", (zone_id,))]
        return z

    def save_zone(self, data: dict, zone_id: int | None = None) -> dict:
        fields = ("name", "device_id", "camera_id", "require_face", "require_pin", "only_in_shift",
                  "is_entrance", "all_staff")
        vals = [data.get(k, 0 if k not in ("name", "device_id", "camera_id") else "") for k in fields]
        if not str(vals[0]).strip():
            raise ValueError("Tên khu vực không được trống")
        if zone_id:
            self.db.q(f"UPDATE zones SET {', '.join(k + '=?' for k in fields)} WHERE id=?", (*vals, zone_id))
        else:
            zone_id = self.db.q(f"INSERT INTO zones({','.join(fields)}) VALUES ({','.join('?' * len(fields))})",
                                vals).lastrowid
        if "employee_ids" in data:
            self.db.q("DELETE FROM zone_permissions WHERE zone_id=?", (zone_id,))
            for eid in data["employee_ids"]:
                self.db.q("INSERT OR IGNORE INTO zone_permissions(zone_id, employee_id) VALUES (?,?)", (zone_id, eid))
        return self.get_zone(zone_id)

    def delete_zone(self, zone_id: int) -> None:
        self.db.q("DELETE FROM zones WHERE id=?", (zone_id,))

    def ensure_default_zones(self) -> None:
        if not self.db.row("SELECT id FROM zones"):
            self.save_zone({"name": "Cửa chính", "device_id": "station-01", "camera_id": "esp32cam-01",
                            "is_entrance": 1, "all_staff": 1})
            self.save_zone({"name": "Phòng server", "device_id": "station-02", "camera_id": "esp32cam-01",
                            "require_face": 1, "require_pin": 1, "only_in_shift": 1})

    # ================= sự kiện từ thiết bị =================
    def note_face(self, employee_id: int, device_id: str) -> None:
        """Gọi mỗi khi AI nhận diện đúng một người (từ ESP32-CAM, web, app...)."""
        self.recent_faces[employee_id] = (self.clock(), device_id)

    def _log(self, zone, emp, uid, method, result, reason, device_id) -> None:
        self.db.q("INSERT INTO access_logs(ts,zone_id,employee_id,uid,method,result,reason,device_id) "
                  "VALUES (?,?,?,?,?,?,?,?)",
                  (datetime.fromtimestamp(self.clock()).replace(microsecond=0).isoformat(),
                   zone["id"] if zone else None, emp["id"] if emp else None, uid, method, result, reason, device_id))

    def _reply(self, decision: str, lines: list[str], emp=None, **extra) -> dict:
        out = {"decision": decision, "lines": [ascii_line(x) for x in lines[:4]],
               "employee": {"id": emp["id"], "code": emp["code"], "name": emp["name"]} if emp else None,
               "unlock_ms": UNLOCK_MS if decision == "GRANTED" else 0}
        out.update(extra)
        return out

    def _deny(self, zone, emp, uid, method, reason, device_id, lines) -> dict:
        self._log(zone, emp, uid, method, "DENIED", reason, device_id)
        now = self.clock()
        streak = [t for t in self.fail_streak.get(uid, []) if now - t < 60] + [now]
        self.fail_streak[uid] = streak
        if len(streak) >= 3:
            self.iot.publish("access_alert", {"device_id": device_id, "uid": uid, "reason": "3 lần sai liên tiếp"})
        return self._reply("DENIED", lines, emp, reason=reason)

    def scan(self, device_id: str, uid: str, pin: str | None = None) -> dict:
        uid = normalize_uid(uid)
        zone = self.db.row("SELECT * FROM zones WHERE device_id=?", (device_id,))
        if not zone:
            return self._reply("DENIED", ["Tram chua gan", "khu vuc", device_id], reason="Trạm chưa gắn khu vực")
        emp = self.db.row("SELECT * FROM employees WHERE rfid_uid=?", (uid,)) if uid else None
        method = "RFID"
        if not emp:
            return self._deny(zone, None, uid, method, "Thẻ chưa đăng ký", device_id, ["THE KHONG HOP LE", uid])
        if not emp["active"] or emp.get("contract_type") == "RESIGNED":
            return self._deny(zone, emp, uid, method, "Nhân viên đã nghỉ việc", device_id,
                              [emp["name"], "Tai khoan da khoa"])
        allowed = zone["all_staff"] or self.db.row(
            "SELECT 1 FROM zone_permissions WHERE zone_id=? AND employee_id=?", (zone["id"], emp["id"]))
        if not allowed:
            return self._deny(zone, emp, uid, method, f"Không có quyền vào {zone['name']}", device_id,
                              [emp["name"], "KHONG CO QUYEN", zone["name"]])
        now_dt = datetime.fromtimestamp(self.clock())
        if zone["only_in_shift"]:
            active_shs = []
            in_any_shift = False
            for d_off in (-1, 0):
                d_str = (now_dt.date() + timedelta(days=d_off)).isoformat()
                for sh in self.hr.shifts_for(emp["id"], d_str):
                    if d_off == 0:
                        active_shs.append(sh["label"])
                    s_dt, e_dt = shift_bounds(now_dt.date() + timedelta(days=d_off), sh["start"], sh["end"])
                    if s_dt - timedelta(minutes=SHIFT_MARGIN_MIN) <= now_dt <= e_dt + timedelta(minutes=SHIFT_MARGIN_MIN):
                        in_any_shift = True
                        break
                if in_any_shift:
                    break
            if not in_any_shift:
                lbl = active_shs[0] if active_shs else ""
                return self._deny(zone, emp, uid, method, f"Ngoài giờ ca ({lbl})", device_id,
                                  [emp["name"], "NGOAI GIO CA", lbl])
        if zone["require_pin"]:
            method += "+PIN"
            if not pin:
                self._log(zone, emp, uid, method, "NEED_PIN", "", device_id)
                return self._reply("NEED_PIN", [emp["name"], "Nhap PIN roi #"], emp)
            if not emp.get("pin_hash"):
                return self._deny(zone, emp, uid, method, "Chưa đặt PIN", device_id, [emp["name"], "CHUA DAT PIN"])
            if not verify_secret(pin, emp["pin_hash"]):
                return self._deny(zone, emp, uid, method, "Sai PIN", device_id, [emp["name"], "SAI PIN"])
        if zone["require_face"]:
            method += "+FACE"
            seen = self.recent_faces.get(emp["id"])
            fresh = seen and self.clock() - seen[0] <= FACE_WINDOW_S and (
                not zone["camera_id"] or seen[1] in (zone["camera_id"], "web-kiosk", "station-sim", "desktop-kiosk"))
            if not fresh:
                self._log(zone, emp, uid, method, "NEED_FACE", "", device_id)
                return self._reply("NEED_FACE", [emp["name"], "Nhin vao camera"], emp,
                                   camera_id=zone["camera_id"], face_window_s=FACE_WINDOW_S)
        # ---- cho phép ----
        bal = self.hr.balance(emp["id"])
        att = None
        att_line = ""
        if zone["is_entrance"]:
            att = self.att.record(emp["id"], now=now_dt, device_id=device_id)
            if att.get("recorded"):
                kind = "VAO" if att["kind"] == "IN" else "RA"
                st = {"ON_TIME": "Dung gio", "LATE": f"Muon {att['minutes_off']}p", "EARLY_LEAVE": "Ve som",
                      "NORMAL_OUT": "Ra ca"}.get(att["status"], "")
                att_line = f"{kind} {att['ts'][11:16]} {st}"
            else:
                reason = att.get("reason", "")
                if reason == "outside_shift_window":
                    return self._deny(
                        zone, emp, uid, method, "Ngoài giờ ca làm", device_id,
                        [f"{emp['code']} [RFID]", "NGOAI GIO CA", "Khong cham duoc", f"Phep: {bal['remaining']:g} ngay"],
                    )
                if reason == "in_cooldown_20m":
                    att_line = f"DA CHAM VAO (doi {att.get('remaining_min', 20)}p)"
                elif reason == "too_early_out":
                    att_line = f"CHUA HET CA ({att.get('shift_end', '')})"
                elif reason == "already_checked_out":
                    att_line = "DA CHAM RA CA NAY"
                else:
                    att_line = "Da cham cong"

        self.fail_streak.pop(uid, None)
        self.last_unlock[device_id] = self.clock()
        self._log(zone, emp, uid, method, "GRANTED", "", device_id)
        lines = [f"Xin chao {emp['name'].split()[-1]}", zone["name"]]
        if att_line:
            lines.append(att_line)
        lines.append(f"Phep con: {bal['remaining']:g} ngay")
        self.iot.publish("access", {"device_id": device_id, "zone": zone["name"], "employee_code": emp["code"],
                                    "method": method, "result": "GRANTED"})
        return self._reply("GRANTED", lines, emp, zone=zone["name"], method=method, attendance=att)

    def door(self, device_id: str, is_open: bool) -> dict:
        zone = self.db.row("SELECT * FROM zones WHERE device_id=?", (device_id,))
        if not is_open:
            self._log(zone, None, "", "DOOR", "CLOSED", "", device_id)
            return {"alert": False}
        recent = self.clock() - self.last_unlock.get(device_id, -1e9) <= FORCED_GRACE_S
        if recent:
            return {"alert": False}
        self._log(zone, None, "", "DOOR", "FORCED", "Cửa mở khi chưa xác thực", device_id)
        self.iot.publish("door_forced", {"device_id": device_id, "zone": zone["name"] if zone else ""})
        return {"alert": True, "lines": ["CANH BAO", "Cua bi mo trai phep"]}

    def logs(self, limit: int = 200, zone_id: int | None = None, employee_id: int | None = None,
             department: str | None = None) -> list[dict]:
        sql = ("SELECT a.*, z.name AS zone, e.name, e.code, e.department FROM access_logs a "
               "LEFT JOIN zones z ON z.id=a.zone_id LEFT JOIN employees e ON e.id=a.employee_id WHERE 1=1")
        p: list = []
        if zone_id:
            sql += " AND a.zone_id=?"; p.append(zone_id)
        if employee_id:
            sql += " AND a.employee_id=?"; p.append(employee_id)
        if department:
            sql += " AND e.department=?"; p.append(department)
        return self.db.rows(sql + " ORDER BY a.id DESC LIMIT ?", (*p, limit))
