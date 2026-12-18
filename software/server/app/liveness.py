"""Phân hệ chống giả mạo khuôn mặt (Anti-Spoofing / Liveness Detection).

Kết hợp 2 tầng bảo vệ dùng thuần OpenCV + NumPy:
  1. Passive Anti-Spoofing + Kiểm tra định vị khung hình (ảnh đơn từ ESP32-CAM / Webcam):
     - Kiểm tra tâm mặt, kích thước mặt, mép khung và độ sáng (`check_framing`).
     - Đánh giá kết cấu sắc nét (Laplacian), phổ tần số cao (FFT Moiré), độ lóa phản quang (HSV)
       và sắc độ da (YCrCb) để phát hiện ảnh in hoặc ảnh chụp qua màn hình điện thoại (`analyze_passive`).
  2. Active Challenge-Response (Web / Mobile / Desktop):
     - Sinh thử thách ngẫu nhiên `turn_left` / `turn_right` dùng 1 lần (`ChallengeStore`).
     - Xác minh góc quay đầu 3D (`yaw_ratio`) từ 5 điểm landmark của YuNet, chuyển động thực giữa
       2 khung hình và độ đồng nhất danh tính SFace (`verify_active_challenge`).
"""
from __future__ import annotations

import secrets
import threading
import time
from typing import Optional

import cv2
import numpy as np

from .face_engine import Detection, FaceMatcher

INSTRUCTIONS = {
    "turn_left": "Quay nhẹ đầu sang TRÁI",
    "turn_right": "Quay nhẹ đầu sang PHẢI",
}


def extract_landmarks(det: Detection | None) -> dict[str, tuple[float, float]] | None:
    """Tách 5 điểm mốc từ vector raw 15 phần tử của YuNet."""
    if det is None or det.raw is None or len(det.raw) < 14:
        return None
    pts = [float(v) for v in det.raw[4:14]]
    if all(abs(v) < 1e-6 for v in pts):
        return None
    return {
        "right_eye": (pts[0], pts[1]),
        "left_eye": (pts[2], pts[3]),
        "nose": (pts[4], pts[5]),
        "right_mouth": (pts[6], pts[7]),
        "left_mouth": (pts[8], pts[9]),
    }


def compute_yaw_ratio(det: Detection | None) -> float | None:
    """Ước lượng độ lệch quay ngang của mặt dựa trên mũi và trung điểm 2 mắt."""
    lm = extract_landmarks(det)
    if lm is None:
        return None
    rx, _ = lm["right_eye"]
    lx, _ = lm["left_eye"]
    nx, _ = lm["nose"]
    eye_dist = abs(lx - rx)
    if eye_dist < 4.0:
        return None
    mid_eye_x = (rx + lx) * 0.5
    return float((nx - mid_eye_x) / eye_dist)


def check_framing(img: np.ndarray, det: Detection | None) -> dict:
    """Kiểm tra vị trí, kích thước khuôn mặt trong khung và độ sáng ảnh."""
    ih, iw = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = float(gray.mean())
    if det is None or iw <= 0 or ih <= 0:
        return {
            "ok": False,
            "hints": ["Đưa khuôn mặt vào giữa khung hình"],
            "center_offset": [0.0, 0.0],
            "size_ratio": 0.0,
            "brightness": round(brightness, 1),
        }

    x, y, w, h = det.box
    cx = (x + w * 0.5) / float(iw)
    cy = (y + h * 0.5) / float(ih)
    dx, dy = cx - 0.5, cy - 0.5
    size_ratio = h / float(ih)
    hints: list[str] = []

    if abs(dx) > 0.24 or abs(dy) > 0.24 or x < 4 or y < 4 or (x + w) > (iw - 4) or (y + h) > (ih - 4):
        hints.append("Đưa khuôn mặt vào chính giữa khung")
    if size_ratio < 0.18:
        hints.append("Lại gần camera hơn")
    elif size_ratio > 0.78:
        hints.append("Lùi ra xa camera một chút")
    if brightness < 40.0:
        hints.append("Ánh sáng yếu, hãy đứng nơi sáng hơn")
    elif brightness > 235.0:
        hints.append("Ánh sáng quá chói, tránh ngược sáng")

    return {
        "ok": len(hints) == 0,
        "hints": hints,
        "center_offset": [round(dx, 3), round(dy, 3)],
        "size_ratio": round(size_ratio, 3),
        "brightness": round(brightness, 1),
    }


def _crop_face_roi(img: np.ndarray, det: Detection) -> np.ndarray | None:
    ih, iw = img.shape[:2]
    x, y, w, h = det.box
    if w <= 8 or h <= 8:
        return None
    pad_x, pad_y = int(w * 0.08), int(h * 0.08)
    x0 = max(0, x - pad_x)
    y0 = max(0, y - pad_y)
    x1 = min(iw, x + w + pad_x)
    y1 = min(ih, y + h + pad_y)
    if x1 <= x0 + 8 or y1 <= y0 + 8:
        return None
    return cv2.resize(img[y0:y1, x0:x1], (96, 96), interpolation=cv2.INTER_AREA)


def _border_bezel_score(img: np.ndarray, det: Detection) -> float:
    """Đo mật độ cạnh sắc ở vùng viền ngay ngoài khuôn mặt (khung màn hình điện thoại / viền ảnh)."""
    ih, iw = img.shape[:2]
    x, y, w, h = det.box
    mx, my = max(6, int(w * 0.14)), max(6, int(h * 0.14))
    x0, y0 = max(0, x - mx), max(0, y - my)
    x1, y1 = min(iw, x + w + mx), min(ih, y + h + my)
    if x1 <= x0 + 16 or y1 <= y0 + 16:
        return 0.0
    patch = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(patch, 60, 160)
    # Xoá vùng lõi khuôn mặt, chỉ xét vành đai viền xung quanh
    ix0, iy0 = max(0, x - x0), max(0, y - y0)
    ix1, iy1 = min(edges.shape[1], ix0 + w), min(edges.shape[0], iy0 + h)
    edges[iy0:iy1, ix0:ix1] = 0
    ring_area = max(1, edges.size - (ix1 - ix0) * (iy1 - iy0))
    return float(np.count_nonzero(edges)) / float(ring_area)


def analyze_passive(img: np.ndarray, det: Detection | None, threshold: float = 0.55) -> dict:
    """Phân tích thụ động phát hiện ảnh in phẳng, ảnh mờ, viền màn hình hoặc lóa màn hình."""
    if det is None:
        return {"passed": False, "spoof_suspected": True, "score": 0.0, "flags": ["no_face"]}
    roi = _crop_face_roi(img, det)
    if roi is None:
        return {"passed": False, "spoof_suspected": True, "score": 0.0, "flags": ["invalid_roi"]}

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    local_contrast = float(np.std(gray))

    # Tỷ lệ năng lượng tần số cao 2D FFT (lưới Moiré màn hình hoặc nhiễu nhân tạo)
    f = np.fft.fftshift(np.fft.fft2(gray.astype(np.float32)))
    mag = np.abs(f)
    yy, xx = np.ogrid[:96, :96]
    dist2 = (yy - 48) ** 2 + (xx - 48) ** 2
    total_energy = float(mag.sum()) + 1e-6
    hf_ratio = float(mag[dist2 > (26 ** 2)].sum() / total_energy)

    # Điểm lóa phản quang màn hình / mặt kính (Value cao, Saturation thấp)
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    specular_ratio = float(np.mean((hsv[:, :, 2] > 240) & (hsv[:, :, 1] < 35)))

    # Độ phong phú sắc độ da trên YCrCb (ảnh in/đơn sắc có std Cr/Cb rất thấp)
    ycrcb = cv2.cvtColor(roi, cv2.COLOR_BGR2YCrCb)
    chroma_std = float((np.std(ycrcb[:, :, 1]) + np.std(ycrcb[:, :, 2])) * 0.5)
    bezel_score = _border_bezel_score(img, det)

    score = 1.0
    flags: list[str] = []
    if sharpness < 20.0:
        score -= 0.40
        flags.append("blur_or_flat")
    if local_contrast < 14.0:
        score -= 0.20
        flags.append("flat_contrast")
    if specular_ratio > 0.12:
        score -= 0.45
        flags.append("screen_glare")
    if chroma_std < 4.0:
        score -= 0.35
        flags.append("low_chroma")
    if hf_ratio > 0.34:
        score -= 0.25
        flags.append("moire_noise")
    if bezel_score > 0.24 and (specular_ratio > 0.08 or chroma_std < 5.0):
        score -= 0.25
        flags.append("screen_bezel")

    score = round(max(0.0, min(1.0, score)), 3)
    passed = score >= threshold
    return {
        "passed": bool(passed),
        "spoof_suspected": bool(not passed),
        "score": score,
        "flags": flags,
        "metrics": {
            "sharpness": round(sharpness, 1),
            "local_contrast": round(local_contrast, 1),
            "hf_ratio": round(hf_ratio, 3),
            "specular_ratio": round(specular_ratio, 3),
            "chroma_std": round(chroma_std, 2),
            "bezel_score": round(bezel_score, 3),
        },
    }


class SpoofGuard:
    """Khoá tạm thời theo thiết bị khi phát hiện nghi vấn giả mạo liên tiếp."""

    def __init__(self, max_strikes: int = 2, cooldown_seconds: float = 5.0, clock=time.monotonic):
        self.max_strikes = max_strikes
        self.cooldown = cooldown_seconds
        self.clock = clock
        self._state: dict[str, dict] = {}
        self._lock = threading.Lock()

    def remaining(self, device_id: str) -> float:
        now = self.clock()
        with self._lock:
            st = self._state.get(device_id)
            if not st:
                return 0.0
            rem = st["locked_until"] - now
            if rem <= 0:
                st["locked_until"] = 0.0
                return 0.0
            return round(rem, 1)

    def record_fail(self, device_id: str) -> int:
        now = self.clock()
        with self._lock:
            st = self._state.setdefault(device_id, {"strikes": 0, "locked_until": 0.0})
            st["strikes"] += 1
            if st["strikes"] >= self.max_strikes:
                st["locked_until"] = now + self.cooldown
                st["strikes"] = 0
            return st["strikes"]

    def record_ok(self, device_id: str) -> None:
        with self._lock:
            self._state.pop(device_id, None)


class ChallengeStore:
    """Kho thử thách xác thực người thật dùng một lần, tự hết hạn theo TTL."""

    def __init__(self, ttl_seconds: float = 20.0):
        self.ttl = ttl_seconds
        self._items: dict[str, dict] = {}
        self._lock = threading.Lock()

    def _prune(self, now: float) -> None:
        expired = [k for k, v in self._items.items() if v["expires_at"] < now]
        for k in expired:
            del self._items[k]

    def create(self, user_id: Optional[int] = None, action: Optional[str] = None) -> dict:
        now = time.monotonic()
        act = action if action in INSTRUCTIONS else secrets.choice(list(INSTRUCTIONS.keys()))
        cid = secrets.token_urlsafe(12)
        with self._lock:
            self._prune(now)
            self._items[cid] = {
                "action": act,
                "user_id": user_id,
                "expires_at": now + self.ttl,
            }
        return {
            "challenge_id": cid,
            "action": act,
            "instruction": INSTRUCTIONS[act],
            "expires_in": int(self.ttl),
        }

    def consume(self, challenge_id: str) -> dict | None:
        now = time.monotonic()
        with self._lock:
            self._prune(now)
            return self._items.pop(challenge_id, None)


def verify_active_challenge(
    action: str,
    img_front: np.ndarray,
    det_front: Detection,
    vec_front: np.ndarray,
    img_action: np.ndarray,
    det_action: Detection | None,
    vec_action: np.ndarray | None,
    mirrored: bool = False,
) -> dict:
    """Xác minh người thật qua 2 khung hình: nhìn thẳng -> quay đầu theo hướng thử thách."""
    if det_action is None or vec_action is None:
        return {"passed": False, "reason": "no_face_action"}

    g1 = cv2.cvtColor(cv2.resize(img_front, (128, 96)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    g2 = cv2.cvtColor(cv2.resize(img_action, (128, 96)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    motion = float(np.mean(np.abs(g1 - g2)))
    if motion < 2.2:
        return {"passed": False, "reason": "static_image", "motion": round(motion, 2)}

    same_person = float(np.dot(FaceMatcher.normalize(vec_front), FaceMatcher.normalize(vec_action)))
    if same_person < 0.42:
        return {"passed": False, "reason": "person_changed", "same_person": round(same_person, 3)}

    lm1 = extract_landmarks(det_front)
    lm2 = extract_landmarks(det_action)
    yaw_front = compute_yaw_ratio(det_front)
    yaw_action = compute_yaw_ratio(det_action)
    if lm1 is None or lm2 is None or yaw_front is None or yaw_action is None:
        return {"passed": False, "reason": "no_landmarks"}

    eye_dist_1 = abs(lm1["left_eye"][0] - lm1["right_eye"][0])
    eye_dist_2 = abs(lm2["left_eye"][0] - lm2["right_eye"][0])
    eye_ratio = eye_dist_2 / max(1.0, eye_dist_1)
    if eye_ratio > 1.08:
        return {"passed": False, "reason": "planar_shift", "eye_ratio": round(eye_ratio, 3)}

    if abs(yaw_front) > 0.18:
        return {"passed": False, "reason": "not_facing_front", "yaw_front": round(yaw_front, 3)}

    # Trên ảnh gốc chưa lật gương: quay đầu sang TRÁI -> mũi dịch sang phải (+x) => delta_yaw > 0
    delta_yaw = yaw_action - yaw_front
    signed_delta = -delta_yaw if mirrored else delta_yaw
    if action == "turn_left":
        ok = signed_delta >= 0.15
    elif action == "turn_right":
        ok = signed_delta <= -0.15
    else:
        ok = abs(signed_delta) >= 0.15

    return {
        "passed": bool(ok),
        "reason": "ok" if ok else "wrong_direction",
        "delta_yaw": round(delta_yaw, 3),
        "motion": round(motion, 2),
        "eye_ratio": round(eye_ratio, 3),
        "same_person": round(same_person, 3),
    }
