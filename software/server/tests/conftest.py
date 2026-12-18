import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings  # noqa: E402
from app.face_engine import Detection  # noqa: E402
from app.iot import IoTPublisher  # noqa: E402


class FakeEngine:
    """Engine giả: ảnh đen = không có mặt; màu chủ đạo (B/G/R) quyết định 'danh tính'.
    Giúp test API mà không cần model ONNX / ảnh người thật."""

    def largest_face_embedding(self, img):
        if img.mean() < 10:
            return None, None
        ch = int(np.argmax(img.reshape(-1, 3).mean(axis=0)))
        vec = np.full(128, 0.01, dtype=np.float32)
        vec[ch * 10:(ch + 1) * 10] = 1.0
        det = Detection((10, 10, 100, 100), 0.99, np.zeros(15, dtype=np.float32))
        return det, vec


def jpeg(color=(0, 0, 255), size=(160, 160)) -> bytes:
    img = np.zeros((size[1], size[0], 3), dtype=np.uint8)
    img[:] = color
    return cv2.imencode(".jpg", img)[1].tobytes()


@pytest.fixture
def jpeg_factory():
    return jpeg


@pytest.fixture
def cfg(tmp_path):
    c = Settings()
    c.db_path = str(tmp_path / "test.db")
    c.cooldown_seconds = 60
    c.liveness_enabled = False  # FakeEngine dùng ảnh đơn sắc 160x160 không có landmark
    return c


@pytest.fixture
def client(cfg):
    from fastapi.testclient import TestClient

    from app.main import create_app
    app = create_app(cfg, engine=FakeEngine(), iot=IoTPublisher())
    with TestClient(app) as c:
        tok = c.post("/api/auth/login", json={"username": "admin", "password": "admin123"}).json()["token"]
        c.headers["Authorization"] = f"Bearer {tok}"
        c.app_ref = app
        yield c

