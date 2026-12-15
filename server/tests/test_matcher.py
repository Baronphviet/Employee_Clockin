"""Unit test phân hệ AI: FaceMatcher (so khớp cosine) và kiểm tra chất lượng ảnh."""
import numpy as np

from app.face_engine import Detection, FaceMatcher, decode_image, image_quality


def vec(seed):
    return np.random.default_rng(seed).normal(size=128).astype(np.float32)


def test_empty_matcher_rejects():
    m = FaceMatcher(0.4)
    r = m.match(vec(1))
    assert r.employee_id is None and not r.accepted


def test_match_same_person_accepted():
    m = FaceMatcher(0.4)
    m.load([(1, vec(1)), (2, vec(2))])
    noisy = vec(1) + 0.1 * vec(99)
    r = m.match(noisy)
    assert r.employee_id == 1 and r.accepted and r.score > 0.9


def test_unknown_person_rejected():
    m = FaceMatcher(0.4)
    m.load([(1, vec(1)), (2, vec(2))])
    r = m.match(vec(3))
    assert not r.accepted


def test_multiple_samples_per_employee_take_max():
    m = FaceMatcher(0.4)
    m.load([(1, vec(10)), (1, vec(11)), (2, vec(12))])
    assert m.match(vec(11)).employee_id == 1
    assert m.size == 3


def test_normalize_zero_vector_safe():
    z = np.zeros(128, dtype=np.float32)
    assert np.all(FaceMatcher.normalize(z) == 0)


def test_threshold_boundary():
    m = FaceMatcher(threshold=1.0)
    m.load([(1, vec(1))])
    assert m.match(vec(1)).accepted  # cosine = 1.0 >= 1.0


def test_decode_image_invalid_returns_none():
    assert decode_image(b"") is None
    assert decode_image(b"not-an-image") is None


def test_image_quality_dark_and_small_face(jpeg_factory):
    dark = decode_image(jpeg_factory((5, 5, 5)))
    q = image_quality(dark)
    assert q["low_light"] and not q["ok"]
    ok_img = decode_image(jpeg_factory((120, 120, 120)))
    small = Detection((0, 0, 30, 30), 0.9, np.zeros(15))
    assert not image_quality(ok_img, small)["ok"]
    assert image_quality(ok_img, Detection((0, 0, 100, 100), 0.9, np.zeros(15)))["ok"]
