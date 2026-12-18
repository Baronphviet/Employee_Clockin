"""Kiểm thử API (dùng FakeEngine thay model AI)."""
from datetime import datetime, timedelta

from app import attcodec


def _assign_active_shift_now(client, emp_id: int, name: str = "CaNow"):
    now = datetime.now()
    st = (now - timedelta(minutes=10)).strftime("%H:%M")
    en = (now + timedelta(minutes=180)).strftime("%H:%M")
    sh = client.post("/api/shifts", json={"name": name, "start": st, "end": en, "grace": 15}).json()
    client.put(f"/api/employees/{emp_id}", json={"shift_ids": [sh["id"]]})


def make_emp(client, code="NV1", name="Nguyễn A"):
    r = client.post("/api/employees", json={"code": code, "name": name, "department": "IT"})
    assert r.status_code == 201
    return r.json()


def test_health(client):
    j = client.get("/api/health").json()
    assert j["status"] == "ok" and j["attcodec"] in ("native", "python-reconstructed")


def test_employee_crud_and_validation(client):
    e = make_emp(client)
    assert client.post("/api/employees", json={"code": "NV1", "name": "x"}).status_code == 409
    assert client.post("/api/employees", json={"code": " ", "name": "x"}).status_code == 422
    assert client.put(f"/api/employees/{e['id']}", json={"position": "Dev"}).json()["position"] == "Dev"
    assert client.get("/api/employees/by-code/NV1").json()["id"] == e["id"]
    assert client.get("/api/employees/999").status_code == 404
    assert client.delete(f"/api/employees/{e['id']}").status_code == 200
    assert client.get("/api/employees").json() == []


def test_enroll_and_recognize(client, jpeg_factory):
    a = make_emp(client, "NV1", "Đỏ")
    b = make_emp(client, "NV2", "Xanh")
    _assign_active_shift_now(client, a["id"], "CaRecNow")
    files = lambda c: {"image": ("f.jpg", jpeg_factory(c), "image/jpeg")}  # noqa: E731
    assert client.post(f"/api/employees/{a['id']}/faces", files=files((0, 0, 255))).status_code == 201
    assert client.post(f"/api/employees/{b['id']}/faces", files=files((255, 0, 0))).status_code == 201
    r = client.post("/api/recognize", files=files((0, 0, 250))).json()
    assert r["recognized"] and r["employee"]["code"] == "NV1"
    assert r["attendance"]["kind"] == "IN"
    # lần 2 ngay sau -> trùng
    r2 = client.post("/api/recognize", files=files((0, 0, 250))).json()
    assert r2["attendance"]["duplicate"] is True
    assert client.get("/api/iot/events").json()[0]["type"] == "attendance"


def test_enroll_no_face_and_bad_image(client, jpeg_factory):
    a = make_emp(client)
    r = client.post(f"/api/employees/{a['id']}/faces", files={"image": ("f.jpg", jpeg_factory((0, 0, 0)), "image/jpeg")})
    assert r.status_code == 422
    r = client.post(f"/api/employees/{a['id']}/faces", files={"image": ("f.jpg", b"xx", "image/jpeg")})
    assert r.status_code == 400


def test_unknown_face(client, jpeg_factory):
    make_emp(client)
    r = client.post("/api/recognize", files={"image": ("f.jpg", jpeg_factory((0, 255, 0)), "image/jpeg")}).json()
    assert r["recognized"] is False and r["reason"] == "unknown"


def test_device_frame_with_packet(client, jpeg_factory):
    a = make_emp(client)
    _assign_active_shift_now(client, a["id"], "CaDevNow")
    client.post(f"/api/employees/{a['id']}/faces", files={"image": ("f.jpg", jpeg_factory((0, 0, 255)), "image/jpeg")})
    body = jpeg_factory((0, 0, 255))
    pkt = attcodec.pack_header(1, 1765500000, len(body)).hex()
    h = {"X-Api-Key": "esp32-demo-key", "X-FA-Packet": pkt, "Content-Type": "image/jpeg"}
    r = client.post("/api/devices/esp32cam-01/frame", content=body, headers=h)
    assert r.status_code == 200 and r.json()["ok"] and r.json()["led"] == "green"
    assert r.json()["packet"]["payload_len"] == len(body)
    assert client.get("/api/devices").json()[0]["id"] == "esp32cam-01"


def test_device_frame_rejects_bad_key_and_bad_packet(client, jpeg_factory):
    body = jpeg_factory()
    assert client.post("/api/devices/x/frame", content=body, headers={"X-Api-Key": "sai"}).status_code == 401
    bad = bytearray(attcodec.pack_header(1, 1, len(body))); bad[5] ^= 1
    r = client.post("/api/devices/x/frame", content=body,
                    headers={"X-Api-Key": "esp32-demo-key", "X-FA-Packet": bytes(bad).hex()})
    assert r.status_code == 400 and "BAD_CRC" in r.json()["detail"]
    wrong_len = attcodec.pack_header(1, 1, len(body) + 5).hex()
    r = client.post("/api/devices/x/frame", content=body,
                    headers={"X-Api-Key": "esp32-demo-key", "X-FA-Packet": wrong_len})
    assert r.status_code == 400


def test_manual_attendance_reports_and_csv(client):
    a = make_emp(client)
    r = client.post(f"/api/attendance/manual?employee_id={a['id']}&ts=2026-12-14T08:25:00")
    assert r.status_code == 201 and r.json()["status"] == "LATE"
    assert client.get("/api/reports/daily?day=2026-12-14").json()["late"] == 1
    m = client.get("/api/reports/monthly?month=2026-12").json()
    assert m[0]["late_minutes"] == 25
    csv = client.get("/api/attendance/export.csv").text
    assert "NV1" in csv and csv.startswith("﻿")


def test_static_pages_served(client):
    assert client.get("/", follow_redirects=False).status_code in (302, 307)
