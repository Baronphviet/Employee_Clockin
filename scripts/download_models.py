"""Tải 2 model ONNX từ github.com/opencv/opencv_zoo (nếu thiếu)."""
import urllib.request
from pathlib import Path

BASE = "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
FILES = {
    "face_detection_yunet_2023mar.onnx": "face_detection_yunet/face_detection_yunet_2023mar.onnx",
    "face_recognition_sface_2021dec.onnx": "face_recognition_sface/face_recognition_sface_2021dec.onnx",
}
dest = Path(__file__).resolve().parents[1] / "software" / "server" / "models"
dest.mkdir(parents=True, exist_ok=True)
for name, path in FILES.items():
    p = dest / name
    if p.exists() and p.stat().st_size > 100_000:
        print("Đã có", name)
        continue
    print("Đang tải", name, "...")
    urllib.request.urlretrieve(BASE + path, p)
    print("  ->", p, p.stat().st_size // 1024, "KB")
