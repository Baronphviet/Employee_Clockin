"""Đăng nhập và phân quyền.

- Mật khẩu / PIN băm bằng PBKDF2-HMAC-SHA256 (thư viện chuẩn, không cần cài thêm).
- Token dạng `<user_id>.<hết hạn>.<chữ ký HMAC>`: không lưu phiên trên server, đủ cho demo.
- 3 vai trò: ADMIN (toàn quyền), MANAGER (trưởng phòng: chỉ phòng mình), EMPLOYEE (chỉ dữ liệu của mình).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
import time
from pathlib import Path

from .db import Database, now_iso

ROLES = ("ADMIN", "MANAGER", "EMPLOYEE")
TOKEN_TTL = 12 * 3600
DEFAULT_EMPLOYEE_PASSWORD = "123456"


def hash_secret(secret: str, salt: bytes | None = None, rounds: int = 120_000) -> str:
    salt = salt or os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", secret.encode(), salt, rounds)
    return f"pbkdf2${rounds}${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"


def verify_secret(secret: str, stored: str) -> bool:
    try:
        _, rounds, salt, dk = stored.split("$")
        calc = hashlib.pbkdf2_hmac("sha256", secret.encode(), base64.b64decode(salt), int(rounds))
        return hmac.compare_digest(calc, base64.b64decode(dk))
    except (ValueError, AttributeError):
        return False


def load_secret_key(db_path: str) -> bytes:
    env = os.environ.get("FA_SECRET")
    if env:
        return env.encode()
    if db_path == ":memory:":
        return secrets.token_bytes(32)
    p = Path(db_path).parent / "secret.key"
    if not p.exists():
        p.write_bytes(secrets.token_bytes(32))
    return p.read_bytes()


class AuthError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status, self.detail = status, detail


class AuthService:
    def __init__(self, db: Database, key: bytes):
        self.db, self.key = db, key

    # ---------- token ----------
    def _sign(self, payload: str) -> str:
        return hmac.new(self.key, payload.encode(), hashlib.sha256).hexdigest()[:32]

    def issue_token(self, user_id: int, now: float | None = None) -> str:
        exp = int((now or time.time()) + TOKEN_TTL)
        payload = f"{user_id}.{exp}"
        return f"{payload}.{self._sign(payload)}"

    def verify_token(self, token: str, now: float | None = None) -> dict:
        try:
            uid, exp, sig = token.split(".")
        except (ValueError, AttributeError):
            raise AuthError(401, "Token không hợp lệ") from None
        if not hmac.compare_digest(sig, self._sign(f"{uid}.{exp}")):
            raise AuthError(401, "Token không hợp lệ")
        if int(exp) < (now or time.time()):
            raise AuthError(401, "Phiên đăng nhập đã hết hạn")
        user = self.get_user(int(uid))
        if not user or not user["active"]:
            raise AuthError(401, "Tài khoản đã bị khoá")
        return user

    # ---------- người dùng ----------
    def get_user(self, user_id: int) -> dict | None:
        u = self.db.row("SELECT u.id, u.username, u.role, u.display_name, u.employee_id, u.active, u.must_change, u.created_at, "
                        "e.name AS employee_name, e.code AS employee_code, e.department AS department "
                        "FROM users u LEFT JOIN employees e ON e.id=u.employee_id WHERE u.id=?", (user_id,))
        return u

    def create_user(self, username: str, password: str, role: str, employee_id: int | None = None,
                    must_change: bool = False, display_name: str = "") -> dict:
        if role not in ROLES:
            raise AuthError(422, f"Vai trò phải là một trong {ROLES}")
        if len(password) < 6:
            raise AuthError(422, "Mật khẩu tối thiểu 6 ký tự")
        if self.db.row("SELECT id FROM users WHERE username=?", (username,)):
            raise AuthError(409, "Tên đăng nhập đã tồn tại")
        cur = self.db.q("INSERT INTO users(username,password_hash,role,display_name,employee_id,must_change,created_at) "
                        "VALUES (?,?,?,?,?,?,?)", (username, hash_secret(password), role, display_name, employee_id,
                                                    1 if must_change else 0, now_iso()))
        return self.get_user(cur.lastrowid)

    def ensure_admin(self) -> None:
        """Lần chạy đầu: tạo admin / admin123 (yêu cầu đổi mật khẩu)."""
        if not self.db.row("SELECT id FROM users WHERE role='ADMIN'"):
            self.create_user("admin", os.environ.get("FA_ADMIN_PASSWORD", "admin123"), "ADMIN",
                             must_change=True, display_name="Quản trị viên hệ thống")

    def list_admins(self) -> list[dict]:
        return self.db.rows(
            "SELECT id, username, display_name, role, active, must_change, created_at "
            "FROM users WHERE role='ADMIN' ORDER BY id"
        )

    def create_admin(self, username: str, password: str, display_name: str = "") -> dict:
        uname = username.strip()
        if not uname or " " in uname or len(uname) < 3 or len(uname) > 32:
            raise AuthError(422, "Tên đăng nhập phải từ 3–32 ký tự và không chứa khoảng trắng")
        return self.create_user(uname, password, "ADMIN", must_change=False, display_name=display_name.strip())

    def update_admin(self, user_id: int, actor_id: int, display_name: str | None = None,
                     active: int | None = None, password: str | None = None) -> dict:
        row = self.db.row("SELECT * FROM users WHERE id=? AND role='ADMIN'", (user_id,))
        if not row:
            raise AuthError(404, "Không tìm thấy tài khoản quản trị viên")
        if active is not None and int(active) == 0:
            if user_id == actor_id:
                raise AuthError(400, "Không thể tự khoá tài khoản đang đăng nhập")
            active_admins = self.db.row("SELECT COUNT(*) AS c FROM users WHERE role='ADMIN' AND active=1")["c"]
            if row["active"] == 1 and active_admins <= 1:
                raise AuthError(400, "Phải giữ lại ít nhất 1 tài khoản quản trị viên hoạt động")
        sets, params = [], []
        if display_name is not None:
            sets.append("display_name=?"); params.append(display_name.strip())
        if active is not None:
            sets.append("active=?"); params.append(1 if int(active) else 0)
        if password is not None and password != "":
            if len(password) < 6:
                raise AuthError(422, "Mật khẩu tối thiểu 6 ký tự")
            sets.append("password_hash=?"); params.append(hash_secret(password))
            sets.append("must_change=0")
        if sets:
            params.append(user_id)
            self.db.q(f"UPDATE users SET {', '.join(sets)} WHERE id=?", params)
        return self.db.row(
            "SELECT id, username, display_name, role, active, must_change, created_at FROM users WHERE id=?",
            (user_id,),
        )

    def delete_admin(self, user_id: int, actor_id: int) -> bool:
        row = self.db.row("SELECT * FROM users WHERE id=? AND role='ADMIN'", (user_id,))
        if not row:
            raise AuthError(404, "Không tìm thấy tài khoản quản trị viên")
        if user_id == actor_id:
            raise AuthError(400, "Không thể tự xoá tài khoản đang đăng nhập")
        active_admins = self.db.row("SELECT COUNT(*) AS c FROM users WHERE role='ADMIN' AND active=1")["c"]
        if row["active"] == 1 and active_admins <= 1:
            raise AuthError(400, "Phải giữ lại ít nhất 1 tài khoản quản trị viên hoạt động")
        return self.db.q("DELETE FROM users WHERE id=? AND role='ADMIN'", (user_id,)).rowcount > 0

    def ensure_employee_account(self, emp: dict) -> dict:
        """Mỗi nhân viên có tài khoản: tên đăng nhập = mã NV, mật khẩu mặc định 123456."""
        u = self.db.row("SELECT id FROM users WHERE employee_id=?", (emp["id"],))
        if u:
            return self.get_user(u["id"])
        return self.create_user(emp["code"], DEFAULT_EMPLOYEE_PASSWORD, "EMPLOYEE", emp["id"], must_change=True)

    def login(self, username: str, password: str) -> dict:
        row = self.db.row("SELECT * FROM users WHERE username=?", (username.strip(),))
        if not row or not verify_secret(password, row["password_hash"]):
            raise AuthError(401, "Sai tên đăng nhập hoặc mật khẩu")
        if row["role"] != "ADMIN":
            raise AuthError(403, "Hệ thống chỉ dành cho tài khoản Quản trị viên")
        if not row["active"]:
            raise AuthError(403, "Tài khoản đã bị khoá")
        return {"token": self.issue_token(row["id"]), "user": self.get_user(row["id"])}

    def change_password(self, user_id: int, old: str, new: str) -> None:
        row = self.db.row("SELECT * FROM users WHERE id=?", (user_id,))
        if not row or not verify_secret(old, row["password_hash"]):
            raise AuthError(401, "Mật khẩu cũ không đúng")
        if len(new) < 6:
            raise AuthError(422, "Mật khẩu mới tối thiểu 6 ký tự")
        self.db.q("UPDATE users SET password_hash=?, must_change=0 WHERE id=?", (hash_secret(new), user_id))

    def set_role(self, employee_id: int, role: str) -> dict:
        if role not in ROLES:
            raise AuthError(422, f"Vai trò phải là một trong {ROLES}")
        self.db.q("UPDATE users SET role=? WHERE employee_id=?", (role, employee_id))
        u = self.db.row("SELECT id FROM users WHERE employee_id=?", (employee_id,))
        return self.get_user(u["id"]) if u else None

    def reset_password(self, employee_id: int) -> None:
        self.db.q("UPDATE users SET password_hash=?, must_change=1 WHERE employee_id=?",
                  (hash_secret(DEFAULT_EMPLOYEE_PASSWORD), employee_id))

    # ---------- phạm vi dữ liệu ----------
    @staticmethod
    def can_see_employee(user: dict, emp: dict) -> bool:
        if user["role"] == "ADMIN":
            return True
        if user["role"] == "MANAGER":
            return emp.get("department", "") == user.get("department", "") or emp["id"] == user["employee_id"]
        return emp["id"] == user["employee_id"]

    @staticmethod
    def require(user: dict, *roles: str) -> None:
        if user["role"] not in roles:
            raise AuthError(403, "Bạn không có quyền thực hiện thao tác này")
