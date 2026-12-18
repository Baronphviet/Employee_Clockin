"""Kiểm thử phân hệ chống giả mạo khuôn mặt (Anti-Spoofing / Liveness)."""
import time

import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.config import Settings
from app.face_engine import Detection
from app.iot import IoTPublisher
from app.liveness import (
    ChallengeStore,
    SpoofGuard,
    analyze_passive,
    check_framing,
    compute_yaw_ratio,
    verify_active_challenge,
)


def _det(box=(70, 50, 180, 180), yaw_offset=0.0):
    x, y, w, h = box
    rx, ry = x + w * 0.35, y + h * 0.35
    lx, ly = x + w * 0.65, y + h * 0.35
    nx, ny = (rx + lx) * 0.5 + yaw_offset * abs(lx - rx), y + h * 0.55
    rmx, rmy = x + w * 0.38, y + h * 0.78
    lmx, lmy = x + w * 0.62, y + h * 0.78
    raw = np.array(
        [x, y, w, h, rx, ry, lx, ly, nx, ny, rmx, rmy, lmx, lmy, 0.99],
        dtype=np.float32,
    )
    return Detection(box, 0.99, raw)


def _natural_face_img(w=320, h=240, yaw_shift=0):
    rng = np.random.default_rng(42 + yaw_shift)
    img = rng.integers(80, 165, size=(h, w, 3), dtype=np.uint8)
    # Vẽ các vùng cấu trúc tự nhiên (tạo sắc độ & biên cạnh thật)
    cx = 160 + yaw_shift
    cv2.ellipse(img, (cx, 120), (55, 72), 0, 0, 360, (125, 155, 205), -1)
    cv2.circle(img, (cx - 20, 102), 8, (40, 40, 45), -1)
    cv2.circle(img, (cx + 20, 102), 8, (40, 40, 45), -1)
    cv2.line(img, (cx, 106), (cx + yaw_shift // 2, 130), (95, 110, 145), 3)
    cv2.ellipse(img, (cx, 152), (18, 6), 0, 0, 180, (90, 90, 155), 2)
    return img


def test_check_framing_hints():
    img = _natural_face_img()
    ok = check_framing(img, _det((85, 35, 150, 165)))
    assert ok["ok"] is True and ok["hints"] == []

    far = check_framing(img, _det((145, 105, 30, 30)))
    assert far["ok"] is False and any("Lại gần" in h for h in far["hints"])

    off = check_framing(img, _det((2, 2, 120, 120)))
    assert off["ok"] is False and any("chính giữa" in h for h in off["hints"])

    dark = np.full((240, 320, 3), 15, dtype=np.uint8)
    d_res = check_framing(dark, _det((85, 35, 150, 165)))
    assert d_res["ok"] is False and any("sáng" in h.lower() for h in d_res["hints"])


def test_analyze_passive_detects_flat_and_glare():
    natural = _natural_face_img()
    p_ok = analyze_passive(natural, _det((85, 35, 150, 165)))
    assert p_ok["passed"] is True and p_ok["spoof_suspected"] is False

    # 1. Ảnh lóa màn hình + đơn sắc -> bị gắn cờ screen_glare + low_chroma
    flat_glare = np.full((240, 320, 3), 130, dtype=np.uint8)
    flat_glare[40:140, 90:210] = (250, 250, 250)  # vùng lóa màn hình
    p_glare = analyze_passive(flat_glare, _det((85, 35, 150, 165)))
    assert p_glare["passed"] is False and p_glare["spoof_suspected"] is True
    assert "screen_glare" in p_glare["flags"]
    assert "low_chroma" in p_glare["flags"]

    # 2. Ảnh in mờ / phẳng -> bị gắn cờ blur_or_flat + low_chroma
    blurred = cv2.GaussianBlur(np.full((240, 320, 3), 120, dtype=np.uint8), (9, 9), 0)
    p_blur = analyze_passive(blurred, _det((85, 35, 150, 165)))
    assert p_blur["passed"] is False and p_blur["spoof_suspected"] is True
    assert "blur_or_flat" in p_blur["flags"]


def test_challenge_store_one_time_and_ttl():
    store = ChallengeStore(ttl_seconds=0.05)
    ch = store.create(user_id=1, action="turn_left")
    assert ch["action"] == "turn_left" and "TRÁI" in ch["instruction"]
    got = store.consume(ch["challenge_id"])
    assert got is not None and got["action"] == "turn_left"
    # Chống dùng lại
    assert store.consume(ch["challenge_id"]) is None

    ch2 = store.create(user_id=1, action="turn_right")
    time.sleep(0.08)
    assert store.consume(ch2["challenge_id"]) is None


def test_verify_active_challenge():
    img1 = _natural_face_img(yaw_shift=0)
    img2_left = _natural_face_img(yaw_shift=14)
    det1 = _det((85, 35, 150, 165), yaw_offset=0.0)
    det2_left = _det((85, 35, 150, 165), yaw_offset=0.25)
    vec = np.ones(128, dtype=np.float32)

    assert compute_yaw_ratio(det1) == 0.0
    # Ảnh tĩnh giống hệt nhau -> từ chối
    r_static = verify_active_challenge("turn_left", img1, det1, vec, img1.copy(), det1, vec)
    assert r_static["passed"] is False and r_static["reason"] == "static_image"

    # Đổi người khác -> từ chối
    other_vec = np.zeros(128, dtype=np.float32)
    other_vec[0] = 1.0
    r_person = verify_active_challenge("turn_left", img1, det1, vec, img2_left, det2_left, other_vec)
    assert r_person["passed"] is False and r_person["reason"] == "person_changed"

    # Quay ngược hướng -> từ chối
    r_wrong = verify_active_challenge("turn_right", img1, det1, vec, img2_left, det2_left, vec)
    assert r_wrong["passed"] is False and r_wrong["reason"] == "wrong_direction"

    # Quay quá ít (0.08 < 0.15) -> từ chối
    det2_tiny = _det((85, 35, 150, 165), yaw_offset=0.08)
    r_tiny = verify_active_challenge("turn_left", img1, det1, vec, img2_left, det2_tiny, vec)
    assert r_tiny["passed"] is False and r_tiny["reason"] == "wrong_direction"

    # Phóng to/đưa ảnh lại gần bất thường -> planar_shift
    det2_zoom = _det((40, 20, 220, 210), yaw_offset=0.25)
    r_zoom = verify_active_challenge("turn_left", img1, det1, vec, img2_left, det2_zoom, vec)
    assert r_zoom["passed"] is False and r_zoom["reason"] == "planar_shift"

    # Quay đúng hướng -> đạt
    r_ok = verify_active_challenge("turn_left", img1, det1, vec, img2_left, det2_left, vec)
    assert r_ok["passed"] is True and r_ok["reason"] == "ok"


def test_spoof_guard_cooldown():
    clk = [100.0]
    g = SpoofGuard(max_strikes=2, cooldown_seconds=5.0, clock=lambda: clk[0])
    assert g.remaining("kiosk") == 0.0
    g.record_fail("kiosk")
    assert g.remaining("kiosk") == 0.0
    g.record_fail("kiosk")
    assert g.remaining("kiosk") == 5.0
    clk[0] += 3.0
    assert g.remaining("kiosk") == 2.0
    clk[0] += 2.1
    assert g.remaining("kiosk") == 0.0
    g.record_fail("kiosk")
    g.record_ok("kiosk")
    g.record_fail("kiosk")
    assert g.remaining("kiosk") == 0.0


class _LivenessFakeEngine:
    """Engine giả có landmark theo màu/độ dịch để test API liveness end-to-end."""

    def largest_face_embedding(self, img):
        if img.mean() < 10:
            return None, None
        # Nếu ảnh có điểm xanh dương đậm góc trên trái -> giả lập quay đầu
        yaw = 0.25 if int(img[5, 5, 0]) > 200 else 0.0
        vec = np.full(128, 0.01, dtype=np.float32)
        vec[20:30] = 1.0
        return _det((85, 35, 150, 165), yaw_offset=yaw), vec


def test_api_recognize_with_liveness(tmp_path):
    from app.main import create_app

    cfg = Settings()
    cfg.db_path = str(tmp_path / "live.db")
    cfg.liveness_enabled = True
    app = create_app(cfg, engine=_LivenessFakeEngine(), iot=IoTPublisher())

    with TestClient(app) as c:
        tok = c.post("/api/auth/login", json={"username": "admin", "password": "admin123"}).json()["token"]
        c.headers["Authorization"] = f"Bearer {tok}"

        health = c.get("/api/health").json()
        assert health["liveness"] == "active+passive"

        from datetime import datetime, timedelta

        now = datetime.now()
        sh = c.post(
            "/api/shifts",
            json={
                "name": "CaLiveNow",
                "start": (now - timedelta(minutes=10)).strftime("%H:%M"),
                "end": (now + timedelta(minutes=180)).strftime("%H:%M"),
                "grace": 15,
            },
        ).json()
        emp = c.post("/api/employees", json={"code": "NV99", "name": "Test Liveness", "shift_ids": [sh["id"]]}).json()
        front = _natural_face_img(yaw_shift=0)
        ok_jpg = cv2.imencode(".jpg", front)[1].tobytes()
        assert c.post(f"/api/employees/{emp['id']}/faces", files={"image": ("f.jpg", ok_jpg, "image/jpeg")}).status_code == 201

        # 1. Đưa ảnh phẳng lóa (spoof) -> bị chặn, không ghi công
        spoof = np.full((240, 320, 3), 250, dtype=np.uint8)
        spoof_jpg = cv2.imencode(".jpg", spoof)[1].tobytes()
        r_spoof = c.post("/api/recognize?device_id=dev-spoof", files={"image": ("s.jpg", spoof_jpg, "image/jpeg")}).json()
        assert r_spoof["recognized"] is False and r_spoof["reason"] == "spoof_suspected"
        assert c.get("/api/attendance").json() == []

        # Lần fail thứ 2 trên cùng device -> kích hoạt khoá tạm cooldown_spoof
        r_spoof2 = c.post("/api/recognize?device_id=dev-spoof", files={"image": ("s.jpg", spoof_jpg, "image/jpeg")}).json()
        assert r_spoof2["reason"] == "spoof_suspected"
        r_locked = c.post("/api/recognize?device_id=dev-spoof", files={"image": ("f.jpg", ok_jpg, "image/jpeg")}).json()
        assert r_locked["recognized"] is False and r_locked["reason"] == "cooldown_spoof"

        # 1b. Chỉ gửi 1 ảnh không kèm challenge khi liveness bật -> bị chặn challenge_required
        r_single = c.post("/api/recognize?device_id=dev-single", files={"image": ("f.jpg", ok_jpg, "image/jpeg")}).json()
        assert r_single["recognized"] is False and r_single["reason"] == "challenge_required"
        assert c.get("/api/attendance").json() == []

        # 1c. Kiểm tra endpoint frame-check hướng dẫn định vị khuôn mặt
        r_fc = c.post("/api/liveness/frame-check", files={"image": ("f.jpg", ok_jpg, "image/jpeg")}).json()
        assert r_fc["has_face"] is True and r_fc["framing"]["ok"] is True

        # 2. Lấy thử thách & gửi ảnh tĩnh giống nhau -> bị chặn liveness_failed
        ch = c.post("/api/liveness/challenge").json()
        r_static = c.post(
            "/api/recognize",
            data={"challenge_id": ch["challenge_id"]},
            files={"image": ("f.jpg", ok_jpg, "image/jpeg"), "challenge_image": ("a.jpg", ok_jpg, "image/jpeg")},
        ).json()
        assert r_static["recognized"] is False and r_static["reason"] == "liveness_failed"
        assert c.get("/api/attendance").json() == []

        # 3. Dùng lại challenge_id đã consume -> challenge_expired
        r_rep = c.post(
            "/api/recognize",
            data={"challenge_id": ch["challenge_id"]},
            files={"image": ("f.jpg", ok_jpg, "image/jpeg"), "challenge_image": ("a.jpg", ok_jpg, "image/jpeg")},
        ).json()
        assert r_rep["recognized"] is False and r_rep["reason"] == "challenge_expired"

        # 4. Tạo challenge mới, gửi ảnh quay đúng hướng -> chấm công thành công
        ch2 = c.post("/api/liveness/challenge").json()
        act = _natural_face_img(yaw_shift=14)
        # Chuyển yaw theo hướng thử thách (mirrored=True đảo dấu khi action == turn_right)
        act[0:12, 0:12] = (240, 20, 20)
        act_jpg = cv2.imencode(".jpg", act)[1].tobytes()
        mirrored = "true" if ch2["action"] == "turn_right" else "false"
        r_ok = c.post(
            "/api/recognize",
            data={"challenge_id": ch2["challenge_id"], "mirrored": mirrored},
            files={"image": ("f.jpg", ok_jpg, "image/jpeg"), "challenge_image": ("a.jpg", act_jpg, "image/jpeg")},
        ).json()
        assert r_ok["recognized"] is True and r_ok["liveness"]["passed"] is True
        assert r_ok["attendance"]["kind"] == "IN"
