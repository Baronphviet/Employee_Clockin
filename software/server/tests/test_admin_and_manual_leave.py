"""Kiểm thử API quản lý tài khoản Admin, nghỉ có phép thủ công và bảng chấm công tổng hợp."""


def _mk_emp(client, code, name, dept="Kỹ thuật"):
    r = client.post("/api/employees", json={"code": code, "name": name, "department": dept})
    assert r.status_code == 201
    return r.json()


def test_admin_management_api(client):
    admins = client.get("/api/admins").json()
    assert len(admins) == 1 and admins[0]["username"] == "admin"

    # Tạo quản trị viên thứ 2
    r = client.post("/api/admins", json={"username": "admin2", "password": "pw123456", "display_name": "Phó GĐ"})
    assert r.status_code == 201
    a2 = r.json()
    assert a2["username"] == "admin2" and a2["display_name"] == "Phó GĐ"

    # Không cho tạo trùng
    assert client.post("/api/admins", json={"username": "admin2", "password": "pw123456"}).status_code == 409

    # Đăng nhập bằng admin2
    tok2 = client.post("/api/auth/login", json={"username": "admin2", "password": "pw123456"}).json()["token"]
    assert client.get("/api/admins", headers={"Authorization": f"Bearer {tok2}"}).status_code == 200

    # Khoá admin2 bằng admin1 -> admin2 bị từ chối đăng nhập
    assert client.put(f"/api/admins/{a2['id']}", json={"active": 0}).json()["active"] == 0
    assert client.post("/api/auth/login", json={"username": "admin2", "password": "pw123456"}).status_code == 403

    # Không cho tự khoá hoặc tự xoá chính mình
    assert client.put("/api/admins/1", json={"active": 0}).status_code == 400
    assert client.delete("/api/admins/1").status_code == 400

    # Xoá admin2
    assert client.delete(f"/api/admins/{a2['id']}").status_code == 200
    assert len(client.get("/api/admins").json()) == 1


def test_manual_leave_and_attendance_overview(client):
    e1 = _mk_emp(client, "NV01", "Nguyễn An", "Kỹ thuật")
    e2 = _mk_emp(client, "NV02", "Trần Bình", "Kinh doanh")

    # Ghi nhận chấm công thủ công & nghỉ có phép thủ công
    att1 = client.post(f"/api/attendance/manual?employee_id={e1['id']}&ts=2026-12-14T08:30:00").json()
    assert att1["status"] == "LATE"

    lv = client.post(
        "/api/leaves/manual",
        json={
            "employee_id": e2["id"],
            "type": "ANNUAL",
            "day_from": "2026-12-14",
            "day_to": "2026-12-15",
            "reason": "Việc gia đình",
        },
    )
    assert lv.status_code == 201 and lv.json()["status"] == "APPROVED"

    # Không cho ghi trùng ngày nghỉ đã duyệt
    assert client.post(
        "/api/leaves/manual",
        json={"employee_id": e2["id"], "type": "SICK", "day_from": "2026-12-14", "day_to": "2026-12-14"},
    ).status_code == 409

    # Lấy overview không lọc -> thấy 1 dòng LATE (NV01 ngày 14), 1 dòng tự ghi ABSENT (NV01 ngày 15) và 2 dòng LEAVE (NV02)
    rows = client.get("/api/attendance/overview?day_from=2026-12-14&day_to=2026-12-15").json()
    assert len(rows) == 4
    only_absent = client.get("/api/attendance/overview?day_from=2026-12-14&day_to=2026-12-15&status=ABSENT").json()
    assert len(only_absent) == 1 and only_absent[0]["code"] == "NV01" and only_absent[0]["day"] == "2026-12-15"

    # Lọc theo trạng thái LEAVE
    only_leave = client.get("/api/attendance/overview?day_from=2026-12-14&day_to=2026-12-15&status=LEAVE").json()
    assert len(only_leave) == 2 and all(r["code"] == "NV02" for r in only_leave)

    # Lọc theo tên / mã và phòng ban (thấy 1 LATE + 1 ABSENT của NV01)
    only_e1 = client.get("/api/attendance/overview?day_from=2026-12-14&day_to=2026-12-15&q=an&department=Kỹ thuật").json()
    assert len(only_e1) == 2 and {x["status"] for x in only_e1} == {"LATE", "ABSENT"}

    # Báo cáo tháng phản ánh đúng ngày nghỉ có phép
    rep = {r["code"]: r for r in client.get("/api/reports/monthly?month=2026-12").json()}
    assert rep["NV02"]["leave_days"] == 2 and rep["NV01"]["late_count"] == 1

    # Xoá bản ghi chấm công và ngày nghỉ có phép -> không còn bản ghi chấm công/nghỉ phép, chỉ còn dòng tự tính Vắng (ABSENT)
    assert client.delete(f"/api/attendance/{att1['id']}").status_code == 200
    assert client.delete(f"/api/leaves/{lv.json()['id']}").status_code == 200
    assert [x for x in client.get("/api/attendance/overview?day_from=2026-12-14&day_to=2026-12-15").json() if x["status"] != "ABSENT"] == []
