"""Phân hệ AI nhận diện khuôn mặt.

Dựa trên mã nguồn mở OpenCV Zoo (github.com/opencv/opencv_zoo):
  - YuNet  (models/face_detection_yunet, giấy phép MIT)   : phát hiện khuôn mặt
  - SFace  (models/face_recognition_sface, Apache-2.0)    : trích vector đặc trưng 128 chiều
Phần phát triển thêm: FaceMatcher (tìm người gần nhất trong CSDL), chọn mặt lớn nhất,
kiểm tra chất lượng ảnh (độ sáng, kích thước mặt), giải mã ảnh JPEG từ ESP32-CAM.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

YUNET_FILE = "face_detection_yunet_2023mar.onnx"
SFACE_FILE = "face_recognition_sface_2021dec.onnx"


@dataclass
class Detection:
    box: tuple[int, int, int, int]  # x, y, w, h
    score: float
    raw: np.ndarray                 # hàng 15 giá trị của YuNet (box + 5 landmark + score)


@dataclass
class MatchResult:
    employee_id: int | None
    score: float
    accepted: bool


def decode_image(data: bytes) -> np.ndarray | None:
    arr = np.frombuffer(data, dtype=np.uint8)
    if arr.size == 0:
        return None
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


def image_quality(img: np.ndarray, det: Detection | None = None) -> dict:
    """Đánh giá nhanh chất lượng: độ sáng trung bình và kích thước mặt."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = float(gray.mean())
    face_px = min(det.box[2], det.box[3]) if det else 0
    ok = 40 <= brightness <= 230 and (det is None or face_px >= 60)
    return {"brightness": round(brightness, 1), "face_px": int(face_px), "ok": bool(ok),
            "low_light": brightness < 40}


class FaceMatcher:
    """So khớp vector đặc trưng bằng cosine similarity (thuần numpy, dễ unit test)."""

    def __init__(self, threshold: float = 0.40):
        self.threshold = threshold
        self._ids = np.zeros((0,), dtype=np.int64)
        self._mat = np.zeros((0, 128), dtype=np.float32)

    @staticmethod
    def normalize(v: np.ndarray) -> np.ndarray:
        v = np.asarray(v, dtype=np.float32).reshape(-1)
        n = float(np.linalg.norm(v))
        return v / n if n > 0 else v

    def load(self, items: list[tuple[int, np.ndarray]]) -> None:
        if not items:
            self._ids = np.zeros((0,), dtype=np.int64)
            self._mat = np.zeros((0, 128), dtype=np.float32)
            return
        self._ids = np.array([i for i, _ in items], dtype=np.int64)
        self._mat = np.stack([self.normalize(v) for _, v in items])

    @property
    def size(self) -> int:
        return int(self._ids.shape[0])

    def match(self, vec: np.ndarray) -> MatchResult:
        if self.size == 0:
            return MatchResult(None, 0.0, False)
        sims = self._mat @ self.normalize(vec)
        # Mẫu có điểm cao nhất thuộc về người có điểm cao nhất (max theo từng người)
        idx = int(np.argmax(sims))
        best_id, best = int(self._ids[idx]), float(sims[idx])
        return MatchResult(best_id, round(best, 4), best >= self.threshold)


class FaceEngine:
    def __init__(self, model_dir: str, score_threshold: float = 0.8):
        md = Path(model_dir)
        det_p, rec_p = md / YUNET_FILE, md / SFACE_FILE
        if not det_p.exists() or not rec_p.exists():
            raise FileNotFoundError(f"Thiếu model trong {md}. Chạy: python scripts/download_models.py")
        self._det = cv2.FaceDetectorYN.create(str(det_p), "", (320, 320), score_threshold, 0.3, 5000)
        self._rec = cv2.FaceRecognizerSF.create(str(rec_p), "")

    def detect(self, img: np.ndarray) -> list[Detection]:
        h, w = img.shape[:2]
        self._det.setInputSize((w, h))
        _, faces = self._det.detect(img)
        if faces is None:
            return []
        out = [Detection(tuple(int(x) for x in f[:4]), float(f[-1]), f) for f in faces]
        return sorted(out, key=lambda d: d.box[2] * d.box[3], reverse=True)

    def embed(self, img: np.ndarray, det: Detection) -> np.ndarray:
        aligned = self._rec.alignCrop(img, det.raw)
        return self._rec.feature(aligned).reshape(-1).astype(np.float32)

    def largest_face_embedding(self, img: np.ndarray):
        dets = self.detect(img)
        if not dets:
            return None, None
        return dets[0], self.embed(img, dets[0])
