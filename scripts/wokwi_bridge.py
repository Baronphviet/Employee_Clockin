"""Cầu nối Wokwi <-> server FaceAttend (chạy trên máy có server).

Wokwi miễn phí không gọi được localhost, nên thiết bị ảo gửi qua MQTT broker công cộng.
Bridge đăng ký các topic của nhóm, chuyển tiếp sang API /api/devices/{id}/frame rồi trả kết quả.

  python scripts/wokwi_bridge.py --topic faceattend-do81edp            # dùng webcam máy tính làm camera
  python scripts/wokwi_bridge.py --topic faceattend-do81edp --no-webcam

Topic (base = faceattend/<topic>):
  base/trigger  JSON {"packet":"<hex 16 byte>","source":"webcam"}  (payload_len = 0)
  base/frame    nhị phân: 16 byte header + JPEG
  base/result   JSON {"led","status","code"}  (KHÔNG gửi họ tên/ảnh lên broker công cộng)

v2 – trạm nhân viên (ESP32 + RC522 + OLED + keypad + khoá cửa, firmware/station):
  base/station/<id>/scan   JSON {"uid":"01:02:03:04","pin":"1234"?}  -> POST /api/access/scan
                           NEED_FACE -> bridge chụp webcam -> /api/devices/<camera>/face-check -> quẹt lại
  base/station/<id>/door   JSON {"open":1|0}                          -> POST /api/access/door
  base/station/<id>/reply  JSON {"decision","lines","unlock_ms","alert"} (tên thật được thay bằng mã NV)
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "software" / "server"))
from app import attcodec  # noqa: E402
from app.access import ascii_line  # noqa: E402

FLAG_BRIDGE = 0x08  # bit 3: ảnh do bridge chụp thay thiết bị


def http_post_frame(server: str, device: str, key: str, jpeg: bytes, header_hex: str) -> tuple[int, dict]:
    req = urllib.request.Request(f"{server}/api/devices/{device}/frame", data=jpeg, method="POST", headers={
        "Content-Type": "image/jpeg", "X-Api-Key": key, "X-FA-Packet": header_hex})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except ValueError:
            return e.code, {}
    except urllib.error.URLError as e:
        return 0, {"detail": f"Không kết nối được server: {e.reason}"}


def http_get(server: str, path: str, key: str) -> tuple[int, list | dict]:
    req = urllib.request.Request(server + path, method="GET", headers={"X-Api-Key": key})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read() or b"[]")
    except urllib.error.HTTPError as e:
        return e.code, []
    except urllib.error.URLError:
        return 0, []


def http_json(server: str, path: str, key: str, body: dict | None = None, data: bytes | None = None,
              ctype: str = "application/json") -> tuple[int, dict]:
    """POST tới server với API key thiết bị; trả (status, json)."""
    raw = json.dumps(body).encode() if body is not None else (data or b"")
    req = urllib.request.Request(server + path, data=raw, method="POST",
                                 headers={"Content-Type": ctype, "X-Api-Key": key})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except ValueError:
            return e.code, {}
    except urllib.error.URLError as e:
        return 0, {"detail": f"Không kết nối được server: {e.reason}"}


class StationBridge:
    """Chuyển tiếp trạm RFID ảo (Wokwi) <-> server. call(path, body|None, jpeg|None) -> (status, json)."""

    def __init__(self, call, camera=None, log=print):
        self.call, self.camera, self.log = call, camera, log

    @staticmethod
    def public_reply(status: int, body: dict) -> dict:
        """Bỏ họ tên/chấm công chi tiết trước khi gửi lên broker công cộng; OLED chỉ hiện mã NV."""
        if status != 200:
            return {"decision": "ERROR", "lines": ["LOI SERVER", f"HTTP {status}"], "unlock_ms": 0}
        lines = list(body.get("lines") or [])
        emp = body.get("employee") or {}
        if emp:
            name, code = emp.get("name", ""), emp.get("code", "")
            full, last = ascii_line(name), (ascii_line(name.split()[-1]) if name else "")
            fixed = []
            for ln in lines:
                if full and full in ln:
                    ln = ln.replace(full, code)
                elif last and ln.startswith("Xin chao ") and ln.endswith(last):
                    ln = "Xin chao " + code
                fixed.append(ln)
            lines = fixed
        out = {"decision": body.get("decision", "ERROR"), "lines": lines[:4], "unlock_ms": body.get("unlock_ms", 0)}
        if "alert" in body:
            out["alert"] = bool(body["alert"])
        return out

    def handle_scan(self, station: str, payload: bytes) -> dict:
        try:
            msg = json.loads(payload.decode("utf-8"))
            uid = str(msg["uid"])
        except (ValueError, KeyError, UnicodeDecodeError):
            return {"decision": "ERROR", "lines": ["GOI TIN LOI"], "unlock_ms": 0}
        req = {"device_id": station, "uid": uid}
        if msg.get("pin"):
            req["pin"] = str(msg["pin"])
        st, body = self.call("/api/access/scan", req, None)
        self.log(f"[station {station}] thẻ {uid} -> {body.get('decision', st)}")
        if st == 200 and body.get("decision") == "NEED_FACE":
            cam = body.get("camera_id") or "esp32cam-01"
            jpeg = self.camera() if self.camera else None
            if not jpeg:
                self.log("  không có webcam để xác thực khuôn mặt")
                return {"decision": "DENIED", "lines": ["KHONG CO CAMERA", "Khong xac thuc mat"], "unlock_ms": 0}
            fst, fbody = self.call(f"/api/devices/{cam}/face-check", None, jpeg)
            self.log(f"  khuôn mặt qua {cam}: {fbody.get('code') or fbody.get('reason') or fst}")
            st, body = self.call("/api/access/scan", req, None)  # quẹt lại sau khi đã có khuôn mặt
            self.log(f"  quẹt lại -> {body.get('decision', st)}")
            if st == 200 and body.get("decision") == "NEED_FACE":  # vẫn không nhận ra -> từ chối rõ ràng
                body = dict(body, decision="DENIED", lines=[(body.get("lines") or [""])[0], "KHONG NHAN RA MAT", "Thu lai"])
        return self.public_reply(st, body)

    def handle_door(self, station: str, payload: bytes) -> dict | None:
        try:
            is_open = bool(int(json.loads(payload.decode("utf-8")).get("open", 0)))
        except (ValueError, TypeError, UnicodeDecodeError):
            return None
        st, body = self.call("/api/access/door", {"device_id": station, "open": is_open}, None)
        if st == 200 and body.get("alert"):
            self.log(f"[station {station}] CẢNH BÁO: cửa mở trái phép")
            return {"decision": "ALARM", "lines": body.get("lines", ["CANH BAO"]), "unlock_ms": 0, "alert": True}
        return None


class Bridge:
    def __init__(self, post, camera=None, log=print):
        """post(jpeg, header_hex) -> (status, body); camera() -> bytes JPEG | None."""
        self.post, self.camera, self.log = post, camera, log
        self.handled = 0

    @staticmethod
    def public_result(status: int, body: dict) -> dict:
        """Chỉ giữ thông tin tối thiểu khi gửi lên broker công cộng."""
        if status != 200:
            return {"led": "red", "status": f"HTTP_{status}", "code": ""}
        return {"led": body.get("led", "red"), "status": body.get("status", ""), "code": body.get("code", "")}

    def handle_frame(self, payload: bytes) -> dict:
        code, meta = attcodec.unpack_header(payload[:attcodec.HEADER_SIZE])
        if code != 0:
            self.log(f"[frame] header lỗi: {attcodec.ERROR_NAMES.get(code, code)}")
            return {"led": "red", "status": attcodec.ERROR_NAMES.get(code, str(code)), "code": ""}
        jpeg = payload[attcodec.HEADER_SIZE:]
        self.log(f"[frame] thiết bị {meta['device_id']} gửi {len(jpeg)} byte ảnh")
        st, body = self.post(jpeg, payload[:attcodec.HEADER_SIZE].hex())
        self.handled += 1
        return self.public_result(st, body)

    def handle_trigger(self, payload: bytes) -> dict:
        try:
            msg = json.loads(payload.decode("utf-8"))
            code, meta = attcodec.unpack_header(bytes.fromhex(msg["packet"]))
        except (ValueError, KeyError, UnicodeDecodeError):
            code, meta = -1, None
        if code != 0:
            self.log(f"[trigger] gói tin lỗi: {attcodec.ERROR_NAMES.get(code, code)}")
            return {"led": "red", "status": attcodec.ERROR_NAMES.get(code, str(code)), "code": ""}
        jpeg = self.camera() if self.camera else None
        if not jpeg:
            self.log("[trigger] không có ảnh từ webcam")
            return {"led": "red", "status": "NO_CAMERA", "code": ""}
        # Đóng gói lại header với độ dài ảnh thật, giữ device_id/ts/flags gốc + cờ BRIDGE
        header = attcodec.pack_header(meta["device_id"], meta["ts"], len(jpeg), meta["flags"] | FLAG_BRIDGE)
        self.log(f"[trigger] thiết bị {meta['device_id']} kích hoạt -> chụp webcam {len(jpeg)} byte")
        st, body = self.post(jpeg, header.hex())
        self.handled += 1
        return self.public_result(st, body)


def make_webcam(index: int):
    import cv2
    backend = cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY

    def grab() -> bytes | None:
        # Mở theo yêu cầu rồi đóng ngay để không chiếm độc quyền webcam của Web/Desktop
        cap = cv2.VideoCapture(index, backend)
        if not cap.isOpened():
            return None
        try:
            for _ in range(3):  # bỏ vài khung đầu ổn định sáng
                cap.grab()
            ok, frame = cap.read()
            if not ok:
                return None
            frame = cv2.resize(frame, (640, 480))
            return cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tobytes()
        finally:
            cap.release()
    return grab


def main():
    ap = argparse.ArgumentParser(description="Cầu nối Wokwi <-> FaceAttend server")
    ap.add_argument("--topic", default="faceattend-do81edp")
    ap.add_argument("--broker", default="broker.hivemq.com")
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--server", default="http://127.0.0.1:8000")
    ap.add_argument("--device", default="esp32cam-wokwi")
    ap.add_argument("--key", default="esp32-demo-key")
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--no-webcam", action="store_true")
    a = ap.parse_args()

    import paho.mqtt.client as mqtt
    camera = None if a.no_webcam else make_webcam(a.camera)
    bridge = Bridge(lambda jpg, hx: http_post_frame(a.server, a.device, a.key, jpg, hx), camera)

    def station_call(path, body, jpeg):
        if jpeg is not None:
            return http_json(a.server, path, a.key, data=jpeg, ctype="image/jpeg")
        return http_json(a.server, path, a.key, body=body)
    stations = StationBridge(station_call, camera)
    base = f"faceattend/{a.topic}"

    def on_connect(c, *_):
        c.subscribe([(base + "/trigger", 1), (base + "/frame", 1), (base + "/status", 1),
                     (base + "/station/+/scan", 1), (base + "/station/+/door", 1)])
        print(f"Đã kết nối {a.broker}, đang nghe {base}/*  -> {a.server}")

    def on_message(c, _u, m):
        if "/station/" in m.topic:
            station, action = m.topic.split("/station/", 1)[1].split("/", 1)
            res = stations.handle_scan(station, m.payload) if action == "scan" else stations.handle_door(station, m.payload)
            if res is not None:
                print("  ->", res)
                c.publish(f"{base}/station/{station}/reply", json.dumps(res), qos=1)
            return
        if m.topic.endswith("/status"):
            print("[status]", m.payload.decode(errors="replace"))
            return
        res = bridge.handle_frame(m.payload) if m.topic.endswith("/frame") else bridge.handle_trigger(m.payload)
        print("  ->", res)
        c.publish(base + "/result", json.dumps(res), qos=1)

    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"fa-bridge-{int(time.time())}")
    c.on_connect, c.on_message = on_connect, on_message
    c.connect(a.broker, a.port, keepalive=30)

    def poll_display():
        last_seq = 0
        initialized = False
        while True:
            st, evts = http_get(a.server, f"/api/iot/display-events?after={last_seq}", a.key)
            if st == 200 and isinstance(evts, list):
                if not initialized:
                    if evts:
                        last_seq = max(int(e.get("seq", 0)) for e in evts)
                    initialized = True
                else:
                    for e in evts:
                        seq = int(e.get("seq", 0))
                        if seq > last_seq:
                            last_seq = seq
                        if e.get("origin") == "station_bridge":
                            continue
                        msg = {
                            "decision": e.get("decision", "INFO"),
                            "source": e.get("source", "FACE"),
                            "lines": list(e.get("lines") or [])[:4],
                            "unlock_ms": int(e.get("unlock_ms", 0) or 0),
                            "code": e.get("code", ""),
                            "shift": e.get("shift", ""),
                            "status": e.get("status", ""),
                        }
                        c.publish(f"{base}/display", json.dumps(msg), qos=1)
                        print(f"[display -> Wokwi] {msg['source']} {msg['decision']} | {msg['lines']}")
            time.sleep(0.4)

    threading.Thread(target=poll_display, daemon=True).start()
    print("att_codec:", attcodec.BACKEND, "| Ctrl+C để dừng")
    try:
        c.loop_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
