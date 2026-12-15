"""ApiClient: gọi REST API của server bằng thư viện chuẩn (urllib) – không phụ thuộc requests."""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
import uuid


class ApiError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(f"[{status}] {detail}")
        self.status, self.detail = status, detail


def encode_multipart(field: str, filename: str, data: bytes, content_type: str = "image/jpeg"):
    boundary = "----FaceAttend" + uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; filename=\"{filename}\"\r\n"
            f"Content-Type: {content_type}\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def encode_multipart_multi(fields: dict | None = None, files: list[tuple[str, str, bytes, str]] | None = None):
    boundary = "----FaceAttend" + uuid.uuid4().hex
    parts: list[bytes] = []
    for k, v in (fields or {}).items():
        if v is None:
            continue
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    for field, filename, data, ctype in (files or []):
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; filename=\"{filename}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n".encode() + data + b"\r\n"
        )
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


class ApiClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000", timeout: float = 10):
        self.base = base_url.rstrip("/")
        self.timeout = timeout
        self.token = ""
        self.user: dict | None = None

    def _req(self, method: str, path: str, params: dict | None = None, json_body=None,
             data: bytes | None = None, headers: dict | None = None):
        url = self.base + "/api" + path
        if params:
            url += "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
        hdr = dict(headers or {})
        if self.token:
            hdr["Authorization"] = "Bearer " + self.token
        if json_body is not None:
            data = json.dumps(json_body).encode()
            hdr["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=hdr)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                raw = r.read()
                ctype = r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            try:
                detail = json.loads(e.read()).get("detail", e.reason)
            except Exception:  # noqa: BLE001
                detail = str(e.reason)
            raise ApiError(e.code, str(detail)) from None
        except urllib.error.URLError as e:
            raise ApiError(0, f"Không kết nối được server {self.base}: {e.reason}") from None
        return json.loads(raw) if "json" in ctype else raw.decode("utf-8")

    # ----- API -----
    def health(self):
        return self._req("GET", "/health")

    # ----- đăng nhập -----
    def login(self, username: str, password: str) -> dict:
        r = self._req("POST", "/auth/login", json_body={"username": username, "password": password})
        self.token, self.user = r["token"], r["user"]
        return r["user"]

    def change_password(self, old: str, new: str):
        return self._req("POST", "/auth/change-password", json_body={"old_password": old, "new_password": new})

    def me(self):
        return self._req("GET", "/me")

    def list_employees(self, q: str = ""):
        return self._req("GET", "/employees", {"q": q})

    def create_employee(self, data: dict):
        return self._req("POST", "/employees", json_body=data)

    def update_employee(self, emp_id: int, data: dict):
        return self._req("PUT", f"/employees/{emp_id}", json_body=data)

    def delete_employee(self, emp_id: int):
        return self._req("DELETE", f"/employees/{emp_id}")

    def enroll_face(self, emp_id: int, jpeg: bytes):
        body, ctype = encode_multipart("image", "face.jpg", jpeg)
        return self._req("POST", f"/employees/{emp_id}/faces", data=body, headers={"Content-Type": ctype})

    def liveness_challenge(self) -> dict:
        return self._req("POST", "/liveness/challenge", json_body={})

    def liveness_frame_check(self, jpeg: bytes) -> dict:
        body, ctype = encode_multipart("image", "probe.jpg", jpeg)
        return self._req("POST", "/liveness/frame-check", data=body, headers={"Content-Type": ctype})

    def recognize(
        self,
        jpeg: bytes,
        device_id: str = "desktop-kiosk",
        record: bool = True,
        challenge_id: str | None = None,
        challenge_jpeg: bytes | None = None,
        require_liveness: bool | None = None,
        mirrored: bool = False,
    ):
        params = {"device_id": device_id, "record": str(record).lower()}
        if require_liveness is not None:
            params["require_liveness"] = str(require_liveness).lower()
        if challenge_id is None and challenge_jpeg is None:
            body, ctype = encode_multipart("image", "frame.jpg", jpeg)
        else:
            files = [("image", "front.jpg", jpeg, "image/jpeg")]
            if challenge_jpeg is not None:
                files.append(("challenge_image", "action.jpg", challenge_jpeg, "image/jpeg"))
            fields = {"challenge_id": challenge_id, "mirrored": "true" if mirrored else "false"}
            body, ctype = encode_multipart_multi(fields, files)
        return self._req("POST", "/recognize", params, data=body, headers={"Content-Type": ctype})

    def attendance(self, day_from=None, day_to=None, employee_id=None, limit=500):
        return self._req("GET", "/attendance", {"day_from": day_from, "day_to": day_to,
                                                 "employee_id": employee_id, "limit": limit})

    def daily(self, day=None):
        return self._req("GET", "/reports/daily", {"day": day})

    def monthly(self, month=None):
        return self._req("GET", "/reports/monthly", {"month": month})

    def export_csv(self, day_from=None, day_to=None) -> str:
        return self._req("GET", "/attendance/export.csv", {"day_from": day_from, "day_to": day_to})

    # ----- v2: quản lý nhân viên -----
    def shifts(self):
        return self._req("GET", "/shifts")

    def leaves(self, status: str | None = "PENDING"):
        return self._req("GET", "/leaves", {"status": status})

    def decide_leave(self, leave_id: int, approve: bool, note: str = ""):
        return self._req("POST", f"/leaves/{leave_id}/decide", json_body={"approve": approve, "note": note})

    def payroll(self, month=None):
        return self._req("GET", "/payroll", {"month": month})

    def payroll_csv(self, month=None) -> str:
        return self._req("GET", "/payroll/export.csv", {"month": month})

    def access_logs(self, limit: int = 200):
        return self._req("GET", "/access/logs", {"limit": limit})

    def set_pin(self, emp_id: int, pin: str):
        return self._req("PUT", f"/employees/{emp_id}/pin", json_body={"pin": pin})
