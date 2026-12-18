"""Unit test kết nối IoT platform (MQTT client giả lập, không cần broker)."""
import json

from app.iot import IoTPublisher


class FakeMqtt:
    def __init__(self):
        self.published, self.on_connect, self.on_disconnect = [], None, None
        self.user = None

    def username_pw_set(self, u): self.user = u
    def connect_async(self, host, port, keepalive=30): self.addr = (host, port)
    def loop_start(self): pass

    def publish(self, topic, payload, qos=0):
        self.published.append((topic, json.loads(payload)))
        return type("R", (), {"rc": 0})()


def test_offline_mode_buffers_events():
    p = IoTPublisher()
    p.publish("attendance", {"employee_code": "NV1"})
    assert p.mode == "offline" and len(p.events) == 1 and p.status()["pending"] == 1


def test_publish_after_connect_flushes_pending():
    fake = FakeMqtt()
    p = IoTPublisher("tb.local", 1883, "TOKEN123", client_factory=lambda: fake)
    assert fake.user == "TOKEN123" and fake.addr == ("tb.local", 1883)
    p.publish("attendance", {"employee_code": "NV1", "score": 0.7})
    assert fake.published == []           # chưa kết nối -> giữ lại
    fake.on_connect()                     # broker kết nối
    assert len(fake.published) == 1 and p.sent == 1
    topic, payload = fake.published[0]
    assert topic == "v1/devices/me/telemetry"
    assert payload["values"] == {"event": "attendance", "employee_code": "NV1", "score": 0.7}


def test_to_telemetry_drops_nested():
    t = IoTPublisher.to_telemetry({"ts": 1, "type": "x", "data": {"a": 1, "b": {"n": 1}, "c": [1]}})
    assert t == {"ts": 1, "values": {"event": "x", "a": 1}}
