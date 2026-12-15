"""Kiểm thử ApiClient với một HTTP server giả lập (không cần server thật)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from faceattend_desktop.client import ApiClient, ApiError, encode_multipart


class Handler(BaseHTTPRequestHandler):
    log_message = lambda *a: None  # noqa: E731
    calls = []

    def _send(self, code, obj, ctype="application/json"):
        data = json.dumps(obj).encode() if ctype == "application/json" else obj.encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.end_headers(); self.wfile.write(data)

    def do_GET(self):
        Handler.calls.append(("GET", self.path, self.headers.get("Authorization")))
        if self.path.startswith("/api/payroll"):
            if self.headers.get("Authorization") != "Bearer tok123":
                return self._send(401, {"detail": "Chưa đăng nhập"})
            return self._send(200, [{"code": "NV1", "net_salary": 1000}])
        if self.path.startswith("/api/health"):
            return self._send(200, {"status": "ok", "version": "1.0.0"})
        if self.path.startswith("/api/employees"):
            return self._send(200, [{"id": 1, "code": "NV1", "name": "An"}])
        if self.path.startswith("/api/attendance/export.csv"):
            return self._send(200, "a,b\n", "text/csv")
        return self._send(404, {"detail": "Không tìm thấy"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); body = self.rfile.read(n)
        Handler.calls.append(("POST", self.path, self.headers.get("Content-Type"), body))
        if self.path.startswith("/api/auth/login"):
            d = json.loads(body)
            if d["password"] != "admin123":
                return self._send(401, {"detail": "Sai tên đăng nhập hoặc mật khẩu"})
            return self._send(200, {"token": "tok123", "user": {"id": 1, "username": d["username"], "role": "ADMIN"}})
        if "/decide" in self.path:
            return self._send(200, {"id": 7, "status": "APPROVED" if json.loads(body)["approve"] else "REJECTED"})
        if self.path.startswith("/api/employees") and self.path.endswith("/faces"):
            return self._send(422, {"detail": "Không phát hiện khuôn mặt trong ảnh"})
        if self.path.startswith("/api/employees"):
            return self._send(201, {"id": 2, **json.loads(body)})
        if self.path.startswith("/api/recognize"):
            return self._send(200, {"recognized": True, "score": 0.8})


@pytest.fixture(scope="module")
def api():
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield ApiClient(f"http://127.0.0.1:{srv.server_port}")
    srv.shutdown()


def test_health_and_list(api):
    assert api.health()["status"] == "ok"
    assert api.list_employees("An")[0]["code"] == "NV1"
    assert Handler.calls[-1] == ("GET", "/api/employees?q=An", None)


def test_create_sends_json(api):
    assert api.create_employee({"code": "NV2", "name": "Bình"})["id"] == 2
    assert Handler.calls[-1][2] == "application/json"


def test_recognize_multipart_and_params(api):
    assert api.recognize(b"\xff\xd8jpeg", record=False)["recognized"]
    method, path, ctype, body = Handler.calls[-1]
    assert "record=false" in path and "device_id=desktop-kiosk" in path
    assert ctype.startswith("multipart/form-data; boundary=") and b"\xff\xd8jpeg" in body


def test_http_error_detail(api):
    with pytest.raises(ApiError) as e:
        api.enroll_face(1, b"x")
    assert e.value.status == 422 and "khuôn mặt" in e.value.detail


def test_csv_text_and_connection_error(api):
    assert api.export_csv() == "a,b\n"
    with pytest.raises(ApiError) as e:
        ApiClient("http://127.0.0.1:1", timeout=1).health()
    assert e.value.status == 0


def test_encode_multipart():
    from faceattend_desktop.client import encode_multipart_multi

    body, ctype = encode_multipart("image", "a.jpg", b"DATA")
    b = ctype.split("boundary=")[1]
    assert body.startswith(f"--{b}".encode()) and body.endswith(f"--{b}--\r\n".encode())

    mbody, mtype = encode_multipart_multi(
        {"challenge_id": "abc123", "mirrored": "false"},
        [("image", "f.jpg", b"IMG1", "image/jpeg"), ("challenge_image", "a.jpg", b"IMG2", "image/jpeg")],
    )
    assert "multipart/form-data; boundary=" in mtype
    assert b"abc123" in mbody and b"IMG1" in mbody and b"IMG2" in mbody


def test_login_sets_bearer_token():
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        c = ApiClient(f"http://127.0.0.1:{srv.server_port}")
        with pytest.raises(ApiError) as e:
            c.payroll("2026-12")
        assert e.value.status == 401
        with pytest.raises(ApiError):
            c.login("admin", "sai")
        assert c.token == ""
        assert c.login("admin", "admin123")["role"] == "ADMIN"
        assert c.payroll("2026-12")[0]["net_salary"] == 1000
        assert Handler.calls[-1] == ("GET", "/api/payroll?month=2026-12", "Bearer tok123")
        assert c.decide_leave(7, False, "Bận")["status"] == "REJECTED"
    finally:
        srv.shutdown()
