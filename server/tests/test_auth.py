"""Unit test đăng nhập, token và quản lý tài khoản Quản trị viên."""
import pytest

from app.auth import AuthError, AuthService, hash_secret, verify_secret
from app.db import Database


@pytest.fixture
def auth():
    db = Database(":memory:")
    db.create_employee({"code": "NV1", "name": "An", "department": "IT"})
    a = AuthService(db, b"k" * 32)
    a.ensure_admin()
    return a


def test_hash_and_verify():
    h = hash_secret("abc123")
    assert h.startswith("pbkdf2$") and verify_secret("abc123", h)
    assert not verify_secret("sai", h) and not verify_secret("x", "rac")


def test_login_ok_wrong_and_admin_only(auth):
    r = auth.login("admin", "admin123")
    assert r["user"]["role"] == "ADMIN" and r["user"]["must_change"] == 1
    with pytest.raises(AuthError) as e:
        auth.login("admin", "sai")
    assert e.value.status == 401

    # Tài khoản không phải ADMIN bị từ chối đăng nhập
    auth.create_user("nv1", "123456", "EMPLOYEE", employee_id=1)
    with pytest.raises(AuthError) as e2:
        auth.login("nv1", "123456")
    assert e2.value.status == 403


def test_token_roundtrip_tamper_and_expiry(auth):
    t = auth.issue_token(1, now=1000)
    assert auth.verify_token(t, now=1001)["username"] == "admin"
    with pytest.raises(AuthError):
        auth.verify_token(t[:-1] + ("0" if t[-1] != "0" else "1"), now=1001)
    with pytest.raises(AuthError) as e:
        auth.verify_token(t, now=1000 + 13 * 3600)
    assert "hết hạn" in e.value.detail
    with pytest.raises(AuthError):
        auth.verify_token("rac", now=1)


def test_admin_crud_and_guards(auth):
    # Không cho tự khoá / tự xoá chính mình hoặc xoá admin cuối cùng
    with pytest.raises(AuthError):
        auth.update_admin(1, actor_id=1, active=0)
    with pytest.raises(AuthError):
        auth.delete_admin(1, actor_id=1)

    a2 = auth.create_admin("admin2", "secret123", "Quản lý 2")
    assert a2["role"] == "ADMIN" and a2["display_name"] == "Quản lý 2"
    assert len(auth.list_admins()) == 2
    assert auth.login("admin2", "secret123")["user"]["id"] == a2["id"]

    # Khoá admin2 -> không đăng nhập được
    auth.update_admin(a2["id"], actor_id=1, active=0)
    with pytest.raises(AuthError) as e:
        auth.login("admin2", "secret123")
    assert e.value.status == 403

    # Mở lại + đổi mật khẩu -> đăng nhập lại thành công
    auth.update_admin(a2["id"], actor_id=1, active=1, password="newpass99")
    assert auth.login("admin2", "newpass99")["user"]["username"] == "admin2"

    # Xoá admin2
    assert auth.delete_admin(a2["id"], actor_id=1) is True
    assert len(auth.list_admins()) == 1


def test_change_password(auth):
    uid = auth.login("admin", "admin123")["user"]["id"]
    with pytest.raises(AuthError):
        auth.change_password(uid, "sai", "matkhaumoi")
    with pytest.raises(AuthError):
        auth.change_password(uid, "admin123", "123")
    auth.change_password(uid, "admin123", "matkhaumoi")
    assert auth.login("admin", "matkhaumoi")["user"]["must_change"] == 0
