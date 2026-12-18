"""Test tích hợp với model thật YuNet/SFace (bỏ qua nếu chưa tải model)."""
from pathlib import Path

import numpy as np
import pytest

from app.config import settings
from app.face_engine import SFACE_FILE, YUNET_FILE, FaceEngine

has_models = (Path(settings.model_dir) / YUNET_FILE).exists() and (Path(settings.model_dir) / SFACE_FILE).exists()
pytestmark = pytest.mark.skipif(not has_models, reason="chưa có model ONNX")


@pytest.fixture(scope="module")
def engine():
    return FaceEngine(settings.model_dir)


def test_no_face_on_blank_image(engine):
    img = np.full((240, 320, 3), 128, dtype=np.uint8)
    assert engine.detect(img) == []
    assert engine.largest_face_embedding(img) == (None, None)


def test_missing_model_dir_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        FaceEngine(str(tmp_path))
