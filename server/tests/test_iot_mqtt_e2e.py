"""Kiểm thử tích hợp MQTT thật: broker amqtt (Python) + paho client + IoTPublisher.
Bỏ qua nếu chưa cài amqtt (pip install amqtt)."""
import asyncio
import json
import socket
import threading
import time

import pytest

amqtt = pytest.importorskip("amqtt.broker")
mqtt = pytest.importorskip("paho.mqtt.client")

from app.iot import IoTPublisher  # noqa: E402


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


@pytest.fixture
def broker():
    port = free_port()
    loop = asyncio.new_event_loop()
    cfg = {"listeners": {"default": {"type": "tcp", "bind": f"127.0.0.1:{port}"}},
           "plugins": {"amqtt.plugins.authentication.AnonymousAuthPlugin": {"allow_anonymous": True}}}
    b = amqtt.Broker(cfg, loop=loop)
    loop.run_until_complete(b.start())
    t = threading.Thread(target=loop.run_forever, daemon=True); t.start()
    yield port
    try:
        asyncio.run_coroutine_threadsafe(b.shutdown(), loop).result(2)
    except Exception:  # noqa: BLE001  (broker test tắt không sạch cũng không ảnh hưởng kết quả)
        pass
    loop.call_soon_threadsafe(loop.stop)


def wait(cond, timeout=5):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if cond():
            return True
        time.sleep(0.05)
    return False


def test_publish_reaches_subscriber(broker):
    got = []
    sub = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="tb-sim")
    sub.on_message = lambda c, u, m: got.append(json.loads(m.payload))
    sub.on_connect = lambda c, *a: c.subscribe("v1/devices/me/telemetry", qos=1)
    sub.connect("127.0.0.1", broker); sub.loop_start()
    time.sleep(0.5)
    pub = IoTPublisher("127.0.0.1", broker, token="")
    assert wait(lambda: pub.mode == "connected")
    pub.publish("attendance", {"employee_code": "NV001", "status": "LATE", "minutes_off": 12})
    assert wait(lambda: got)
    assert got[0]["values"] == {"event": "attendance", "employee_code": "NV001", "status": "LATE", "minutes_off": 12}
    sub.loop_stop()
