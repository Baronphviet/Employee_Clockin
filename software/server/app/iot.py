"""Kết nối IoT platform mã nguồn mở ThingsBoard qua MQTT.

ThingsBoard Device API: client đăng nhập MQTT với username = access token của
thiết bị, publish JSON lên topic `v1/devices/me/telemetry`.
Nếu chưa cấu hình (FA_MQTT_HOST rỗng) hoặc mất kết nối, sự kiện vẫn được lưu
vào bộ đệm nội bộ để xem trên Web (/api/iot/events) và gửi lại khi có mạng.
"""
from __future__ import annotations

import json
import threading
import time
from collections import deque

try:
    import paho.mqtt.client as mqtt
except Exception:  # paho không bắt buộc cho chế độ offline
    mqtt = None


class IoTPublisher:
    def __init__(self, host: str = "", port: int = 1883, token: str = "",
                 topic: str = "v1/devices/me/telemetry", maxlen: int = 200, client_factory=None):
        self.host, self.port, self.token, self.topic = host, port, token, topic
        self.events: deque = deque(maxlen=maxlen)
        self.pending: deque = deque(maxlen=1000)
        self.sent = 0
        self._client = None
        self._connected = False
        self._lock = threading.Lock()
        self._factory = client_factory
        if host:
            self._connect()

    @property
    def mode(self) -> str:
        if not self.host:
            return "offline"
        return "connected" if self._connected else "disconnected"

    def _connect(self):
        try:
            if self._factory:
                c = self._factory()
            elif mqtt is not None:
                c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="faceattend-server")
            else:
                return
            if self.token:
                c.username_pw_set(self.token)
            c.on_connect = lambda *a, **k: self._on_conn(True)
            c.on_disconnect = lambda *a, **k: self._on_conn(False)
            c.connect_async(self.host, self.port, keepalive=30)
            c.loop_start()
            self._client = c
        except Exception as e:  # không để lỗi mạng làm sập server
            self.events.append({"ts": time.time(), "type": "error", "data": {"msg": str(e)}})

    def _on_conn(self, ok: bool):
        self._connected = ok
        if ok:
            self.flush()

    def publish(self, event_type: str, data: dict) -> dict:
        evt = {"ts": int(time.time() * 1000), "type": event_type, "data": data}
        with self._lock:
            self.events.append(evt)
            self.pending.append(evt)
        self.flush()
        return evt

    @staticmethod
    def to_telemetry(evt: dict) -> dict:
        """Chuyển sự kiện sang định dạng telemetry ThingsBoard {ts, values}."""
        values = {"event": evt["type"]}
        for k, v in evt["data"].items():
            if isinstance(v, (int, float, str, bool)) or v is None:
                values[k] = v
        return {"ts": evt["ts"], "values": values}

    def flush(self) -> int:
        if not (self._client and self._connected):
            return 0
        n = 0
        with self._lock:
            while self.pending:
                evt = self.pending[0]
                res = self._client.publish(self.topic, json.dumps(self.to_telemetry(evt)), qos=1)
                if getattr(res, "rc", 0) != 0:
                    break
                self.pending.popleft()
                n += 1
        self.sent += n
        return n

    def status(self) -> dict:
        return {"mode": self.mode, "host": self.host, "port": self.port, "topic": self.topic,
                "sent": self.sent, "pending": len(self.pending), "buffered_events": len(self.events)}
