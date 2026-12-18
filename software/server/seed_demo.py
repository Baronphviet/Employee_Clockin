"""Tạo dữ liệu mẫu để demo: nhân viên (hồ sơ mở rộng, lương, thẻ RFID, PIN), phòng ban, ca,
tài khoản, đơn nghỉ phép và lịch sử chấm công 10 ngày. Chạy lại nhiều lần vẫn an toàn.
Khuôn mặt KHÔNG tạo sẵn: hãy đăng ký khuôn mặt thật qua Desktop/Web."""
import random
import sys
from datetime import date, datetime, timedelta

from app.access import AccessService
from app.attendance import AttendanceService
from app.auth import AuthService, hash_secret, load_secret_key
from app.config import settings
from app.db import Database
from app.hr import HRService
from app.iot import IoTPublisher

# code, tên, phòng, chức vụ, lương CB, phụ cấp, thẻ RFID (preset của Wokwi), hợp đồng, ca
EMPLOYEES = [
    ("NV001", "Nguyễn Văn An", "Kỹ thuật", "Kỹ sư nhúng", 18_000_000, 1_000_000, "01:02:03:04", "OFFICIAL", "Hành chính"),
    ("NV002", "Trần Thị Bình", "Nhân sự", "Trưởng phòng", 25_000_000, 2_000_000, "11:22:33:44", "OFFICIAL", "Hành chính"),
    ("NV003", "Lê Hoàng Cường", "Kỹ thuật", "Lập trình viên", 15_000_000, 500_000, "55:66:77:88", "PROBATION", "Ca sáng"),
    ("NV004", "Phạm Minh Dũng", "Kinh doanh", "Nhân viên", 12_000_000, 800_000, "C0:FF:EE:99", "OFFICIAL", "Ca chiều"),
    ("NV005", "Võ Thị Hà", "Kế toán", "Kế toán viên", 14_000_000, 600_000, "", "PART_TIME", "Hành chính"),
]
DEMO_PIN = "1234"


def main(days: int = 10):
    db = Database(settings.db_path)
    hr = HRService(db, (settings.shift_start, settings.shift_end, settings.grace_minutes))
    hr.ensure_default_shifts()
    shifts = {s["name"]: s["id"] for s in hr.list_shifts()}
    auth = AuthService(db, load_secret_key(settings.db_path))
    auth.ensure_admin()
    ids = {}
    for code, name, dep, pos, sal, allw, uid, ctype, shift in EMPLOYEES:
        e = db.get_employee_by_code(code) or db.create_employee(
            {"code": code, "name": name, "department": dep, "position": pos,
             "email": code.lower() + "@congty.vn", "phone": "09" + code[-3:] + "12345"})
        if not e.get("base_salary"):  # nâng cấp dữ liệu cũ (v1) lên hồ sơ mở rộng
            e = db.update_employee(e["id"], {"base_salary": sal, "allowance": allw, "rfid_uid": uid or None,
                                             "contract_type": ctype, "shift_id": shifts.get(shift),
                                             "hire_date": "2025-0%d-01" % (int(code[-1]) + 1)})
            db.q("UPDATE employees SET pin_hash=? WHERE id=?", (hash_secret(DEMO_PIN, rounds=20_000), e["id"]))
        auth.ensure_employee_account(e)
        ids[code] = e["id"]
    hr.sync_departments()
    hr.upsert_department("Kỹ thuật", ids["NV001"])
    auth.set_role(ids["NV001"], "MANAGER")   # trưởng phòng Kỹ thuật
    auth.set_role(ids["NV002"], "MANAGER")
    hr.upsert_department("Nhân sự", ids["NV002"])

    acc = AccessService(db, hr, None, IoTPublisher())
    acc.ensure_default_zones()
    server = [z for z in acc.list_zones() if z["device_id"] == "station-02"]
    if server and not server[0]["employee_ids"]:
        z = server[0]
        z["employee_ids"] = [ids["NV001"], ids["NV003"]]
        acc.save_zone(z, z["id"])

    if not hr.list_leaves():
        d = date.today()
        nxt = d + timedelta(days=(7 - d.weekday()))  # thứ Hai tuần sau
        lv = hr.create_leave(ids["NV003"], "ANNUAL", nxt.isoformat(), (nxt + timedelta(days=1)).isoformat(), "Về quê")
        hr.create_leave(ids["NV004"], "SICK", (nxt + timedelta(days=2)).isoformat(),
                        (nxt + timedelta(days=2)).isoformat(), "Khám bệnh")
        hr.decide_leave(lv["id"], True, approver_id=1, note="Đồng ý")

    if db.list_attendance(limit=1):
        print("Đã có dữ liệu chấm công, bỏ qua phần lịch sử.")
        return
    att = AttendanceService(db, settings.shift_start, settings.shift_end, settings.grace_minutes, 0,
                            shift_resolver=hr.shift_for, leave_resolver=hr.leave_on)
    rnd = random.Random(2026)
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    for d in range(days, 0, -1):
        day = today - timedelta(days=d)
        if day.weekday() >= 5:
            continue
        for emp in ids.values():
            if rnd.random() < 0.08:
                continue  # vắng
            sh = hr.shift_for(emp, day.date().isoformat())
            t_in = day + timedelta(minutes=sh["start"] + rnd.randint(-20, 15))
            t_out = day + timedelta(minutes=sh["end"] + rnd.randint(-15, 40))
            att.record(emp, t_in, device_id="esp32cam-01", score=round(rnd.uniform(0.5, 0.8), 3))
            att.record(emp, t_out, device_id="esp32cam-01", score=round(rnd.uniform(0.5, 0.8), 3))
    print(f"Đã tạo {len(ids)} nhân viên, tài khoản (mật khẩu 123456, PIN {DEMO_PIN}) và dữ liệu {days} ngày "
          f"-> {settings.db_path}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
