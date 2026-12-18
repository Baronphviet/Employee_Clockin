"""Đọc webcam bằng OpenCV trong luồng nền (Windows dùng DirectShow để mở nhanh)."""
from __future__ import annotations

import sys
import threading

import cv2


class Camera:
    def __init__(self, index: int = 0):
        self.index = index
        self._cap = None
        self._frame = None
        self._lock = threading.Lock()
        self._run = False

    def start(self) -> bool:
        api = cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY
        self._cap = cv2.VideoCapture(self.index, api)
        if not self._cap.isOpened():
            return False
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self._run = True
        threading.Thread(target=self._loop, daemon=True).start()
        return True

    def _loop(self):
        while self._run:
            ok, f = self._cap.read()
            if ok:
                with self._lock:
                    self._frame = f

    def frame(self):
        with self._lock:
            return None if self._frame is None else self._frame.copy()

    def jpeg(self, quality: int = 85) -> bytes | None:
        f = self.frame()
        if f is None:
            return None
        return cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, quality])[1].tobytes()

    def stop(self):
        self._run = False
        if self._cap is not None:
            self._cap.release()
