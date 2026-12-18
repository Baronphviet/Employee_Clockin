"""Kiểm thử API v2: xác thực ADMIN duy nhất, ca làm việc, RFID, trạm ra vào."""
from datetime import datetime, timedelta

KEY = {"X-Api-Key": "esp32-demo-key"}


def _assign_active_shift_now(client, emp_id: int, name: str = "CaNow"):
    now = datetime.now()
    st = (now - timedelta(minutes=10)).strftime("%H:%M")
    en = (now + timedelta(minutes=180)).strftime("%H:%M")
    sh = client.post("/api/shifts", json={"name": name, "start": st, "end": en, "grace": 15}).json()
    client.put(f"/api/employees/{emp_id}", json={"shift_ids": [sh["id"]]})


def login(client, username, password="admin123"):
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def mk(client, code, name, dept="IT", **kw):
    r = client.post("/api/employees", json={"code": code, "name": name, "department": dept, **kw})
    assert r.status_code == 201, r.text
    return r.json()


def test_requires_login_and_no_employee_accounts(client):
    no_auth = {"Authorization": ""}
    assert client.get("/api/employees", headers=no_auth).status_code == 401
    assert client.get("/api/employees", headers={"Authorization": "Bearer rac"}).status_code == 401
    assert client.get("/api/health", headers=no_auth).status_code == 200

    mk(client, "NV1", "An")
    # Tạo nhân viên không tạo tài khoản đăng nhập riêng nữa
    assert client.post("/api/auth/login", json={"username": "NV1", "password": "123456"}).status_code == 401


def test_shifts_and_schedule(client):
    mk(client, "NV1", "An")
    shifts = client.get("/api/shifts").json()
    assert {s["name"] for s in shifts} >= {"Hành chính", "Ca sáng", "Ca chiều", "Ca đêm"}
    r = client.post("/api/shifts", json={"name": "Ca gãy", "start": "07:00", "end": "11:00", "grace": 0})
    assert r.status_code == 201
    assert client.post("/api/shifts", json={"name": "Ca đêm phụ", "start": "23:00", "end": "05:00"}).status_code == 201
    assert client.post("/api/shifts", json={"name": "Lỗi", "start": "08:00", "end": "08:00"}).status_code == 422
    sid = r.json()["id"]
    assert client.put("/api/schedule/override", json={"employee_id": 1, "day": "2026-12-14",
                                                      "shift_id": sid}).json()["shift"].startswith("Ca gãy")
    sch = client.get("/api/schedule?day_from=2026-12-14&days=2").json()
    assert sch[0]["days"][0]["shift"].startswith("Ca gãy")


def test_rfid_unique_and_pin(client):
    mk(client, "NV1", "An", rfid_uid="01020304")
    r = client.post("/api/employees", json={"code": "NV2", "name": "B", "rfid_uid": "01:02:03:04"})
    assert r.status_code == 409
    assert client.get("/api/employees/1").json()["rfid_uid"] == "01:02:03:04"
    assert client.put("/api/employees/1/pin", json={"pin": "12"}).status_code == 422
    assert client.put("/api/employees/1/pin", json={"pin": "2468"}).status_code == 200
    assert client.get("/api/employees/1").json()["has_pin"] is True


def test_station_scan_door_and_logs(client):
    emp = mk(client, "NV1", "An", rfid_uid="01:02:03:04")
    _assign_active_shift_now(client, emp["id"], "CaStationNow")
    assert client.post("/api/access/scan", json={"device_id": "station-01", "uid": "01:02:03:04"}).status_code == 401
    r = client.post("/api/access/scan", json={"device_id": "station-01", "uid": "01:02:03:04"}, headers=KEY).json()
    assert r["decision"] == "GRANTED" and r["attendance"]["kind"] == "IN"
    r = client.post("/api/access/door", json={"device_id": "station-02", "open": True}, headers=KEY).json()
    assert r["alert"] is True
    logs = client.get("/api/access/logs").json()
    assert [x["result"] for x in logs][:2] == ["FORCED", "GRANTED"]
    zones = client.get("/api/zones").json()
    assert [z["name"] for z in zones] == ["Cửa chính", "Phòng server"]


def test_face_check_feeds_access(client, jpeg_factory):
    mk(client, "NV1", "An", rfid_uid="01:02:03:04")
    client.post("/api/employees/1/faces", files={"image": ("f.jpg", jpeg_factory((0, 0, 255)), "image/jpeg")})
    client.put("/api/employees/1/pin", json={"pin": "1234"})
    client.put("/api/zones/2", json={"name": "Phòng server", "device_id": "station-02", "camera_id": "esp32cam-01",
                                     "require_face": 1, "require_pin": 1, "employee_ids": [1]})
    scan = {"device_id": "station-02", "uid": "01:02:03:04", "pin": "1234"}
    assert client.post("/api/access/scan", json=scan, headers=KEY).json()["decision"] == "NEED_FACE"
    r = client.post("/api/devices/esp32cam-01/face-check", content=jpeg_factory((0, 0, 255)), headers=KEY).json()
    assert r == {"recognized": True, "code": "NV1", "reason": ""}
    assert client.post("/api/access/scan", json=scan, headers=KEY).json()["decision"] == "GRANTED"
    assert client.get("/api/attendance").json() == []  # face-check không ghi chấm công


def test_change_password(client):
    h = login(client, "admin", "admin123")
    assert client.post("/api/auth/change-password", json={"old_password": "admin123", "new_password": "moi123456"},
                       headers=h).json()["ok"]
    assert client.post("/api/auth/login", json={"username": "admin", "password": "admin123"}).status_code == 401
