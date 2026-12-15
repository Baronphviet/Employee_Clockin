"""Giả lập ESP32-CAM: gửi ảnh JPEG + header att_codec tới server đúng như firmware.

Dùng khi chưa có mạch thật:
  python firmware/simulator/esp32_sim.py --webcam            # chụp từ webcam mỗi 3 giây
  python firmware/simulator/esp32_sim.py --image anh.jpg     # gửi 1 ảnh
  python firmware/simulator/esp32_sim.py --image anh.jpg --corrupt   # thử gói tin hỏng CRC
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "server"))
from app import attcodec  # noqa: E402  (dùng đúng module mã máy như firmware)


def build_request(url: str, key: str, jpeg: bytes, device_id: int = 1, flags: int = 0x01,
                  corrupt: bool = False, ts: int | None = None) -> urllib.request.Request:
    hdr = bytearray(attcodec.pack_header(device_id, int(ts or time.time()), len(jpeg), flags))
    if corrupt:
        hdr[6] ^= 0xFF
    return urllib.request.Request(url, data=jpeg, method="POST", headers={
        "Content-Type": "image/jpeg", "X-Api-Key": key, "X-FA-Packet": bytes(hdr).hex()})


def send(req: urllib.request.Request) -> tuple[int, dict]:
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def led_symbol(resp: dict) -> str:
    return {"green": "🟢", "yellow": "🟡", "red": "🔴"}.get(resp.get("led", ""), "⚪")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="http://127.0.0.1:8000")
    ap.add_argument("--device", default="esp32cam-sim")
    ap.add_argument("--key", default="esp32-demo-key")
    ap.add_argument("--image")
    ap.add_argument("--webcam", action="store_true")
    ap.add_argument("--interval", type=float, default=3.0)
    ap.add_argument("--corrupt", action="store_true")
    a = ap.parse_args()
    url = f"{a.server}/api/devices/{a.device}/frame"
    print(f"[sim] att_codec backend = {attcodec.BACKEND}; gửi tới {url}")
    if a.image:
        code, resp = send(build_request(url, a.key, Path(a.image).read_bytes(), corrupt=a.corrupt))
        print(code, led_symbol(resp), resp)
        return
    if a.webcam:
        import cv2
        cap = cv2.VideoCapture(0)
        try:
            while True:
                ok, frame = cap.read()
                if ok:
                    jpg = cv2.imencode(".jpg", cv2.resize(frame, (640, 480)), [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes()
                    code, resp = send(build_request(url, a.key, jpg))
                    print(time.strftime("%H:%M:%S"), code, led_symbol(resp), resp.get("name"), resp.get("status"))
                time.sleep(a.interval)
        except KeyboardInterrupt:
            pass
        finally:
            cap.release()
        return
    ap.print_help()


if __name__ == "__main__":
    main()
