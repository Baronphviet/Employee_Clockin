"""Cấu hình hệ thống (đọc từ biến môi trường, có giá trị mặc định để chạy demo)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = Path(__file__).resolve().parents[3]


def _hhmm(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 60 + int(m)


@dataclass
class Settings:
    db_path: str = field(default_factory=lambda: os.environ.get("FA_DB", str(SERVER_DIR / "data" / "faceattend.db")))
    model_dir: str = field(default_factory=lambda: os.environ.get("FA_MODEL_DIR", str(SERVER_DIR / "models")))
    # Ngưỡng cosine của SFace (theo opencv_zoo: 0.363); để 0.40 cho chặt hơn khi chấm công
    match_threshold: float = field(default_factory=lambda: float(os.environ.get("FA_THRESHOLD", "0.40")))
    shift_start: int = field(default_factory=lambda: _hhmm(os.environ.get("FA_SHIFT_START", "08:00")))
    shift_end: int = field(default_factory=lambda: _hhmm(os.environ.get("FA_SHIFT_END", "17:00")))
    grace_minutes: int = field(default_factory=lambda: int(os.environ.get("FA_GRACE", "10")))
    cooldown_seconds: int = field(default_factory=lambda: int(os.environ.get("FA_COOLDOWN", "60")))
    device_api_key: str = field(default_factory=lambda: os.environ.get("FA_DEVICE_KEY", "esp32-demo-key"))
    liveness_enabled: bool = field(default_factory=lambda: os.environ.get("FA_LIVENESS", "1") != "0")
    liveness_passive_threshold: float = field(default_factory=lambda: float(os.environ.get("FA_LIVENESS_PASSIVE", "0.55")))
    # IoT platform (ThingsBoard). Để trống MQTT host -> chỉ ghi log nội bộ.
    mqtt_host: str = field(default_factory=lambda: os.environ.get("FA_MQTT_HOST", ""))
    mqtt_port: int = field(default_factory=lambda: int(os.environ.get("FA_MQTT_PORT", "1883")))
    mqtt_token: str = field(default_factory=lambda: os.environ.get("FA_MQTT_TOKEN", ""))
    mqtt_topic: str = field(default_factory=lambda: os.environ.get("FA_MQTT_TOPIC", "v1/devices/me/telemetry"))


settings = Settings()
