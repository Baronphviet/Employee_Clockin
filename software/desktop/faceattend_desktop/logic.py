"""Logic thuần của app Desktop (không phụ thuộc Tkinter/camera) -> unit test được."""
from __future__ import annotations

import time

STATUS_VI = {"ON_TIME": "Đúng giờ", "LATE": "Đi muộn", "EARLY_LEAVE": "Về sớm", "NORMAL_OUT": "Ra ca"}
KIND_VI = {"IN": "VÀO", "OUT": "RA"}
COLORS = {"ok": "#0f6e56", "warn": "#b86e00", "err": "#b3261e", "info": "#2d5b9a"}


class Throttle:
    """Chỉ cho gửi ảnh nhận diện mỗi `interval` giây và khi không có request đang chạy."""

    def __init__(self, interval: float = 1.5, clock=time.monotonic):
        self.interval, self.clock = interval, clock
        self._last = -1e9
        self.busy = False

    def ready(self) -> bool:
        return not self.busy and (self.clock() - self._last) >= self.interval

    def start(self):
        self.busy = True
        self._last = self.clock()

    def done(self):
        self.busy = False


def format_result(res: dict | None) -> tuple[str, str]:
    """Trả (thông điệp, tông màu) để hiển thị trên kiosk."""
    if not res:
        return "Lỗi kết nối server", "err"
    reason = res.get("reason")
    if reason == "no_face":
        return "Không thấy khuôn mặt", "warn"
    if reason == "spoof_suspected":
        return "Từ chối: phát hiện nghi vấn giả mạo (ảnh/màn hình)", "err"
    if reason == "cooldown_spoof":
        return f"Tạm khoá {res.get('retry_after', 5)}s do nghi vấn giả mạo liên tiếp", "err"
    if reason == "liveness_failed":
        return "Xác thực người thật chưa đạt – hãy quay nhẹ đầu theo hướng dẫn", "err"
    if reason == "challenge_expired":
        return "Hết giờ thử thách xác thực – đang lấy thử thách mới", "warn"
    if res.get("not_you"):
        return "Khuôn mặt không khớp tài khoản", "err"
    if not res.get("recognized"):
        return f"Không nhận ra – điểm {res.get('score', 0):.2f}", "err"
    name = res["employee"]["name"]
    a = res.get("attendance") or {}
    if not a:
        return f"{name} (điểm {res['score']:.2f})", "ok"
    ar = a.get("reason")
    if ar == "in_cooldown_20m":
        return f"{name} – đã chấm vào ca, khóa chống trùng còn {a.get('remaining_min', 20)} phút", "info"
    if ar == "too_early_out":
        return f"{name} – đang trong ca, chỉ chấm ra sau {a.get('shift_end', 'hết ca')}", "warn"
    if ar == "already_checked_out":
        return f"{name} – đã chấm ra ca này rồi", "info"
    if ar == "outside_shift_window":
        return f"{name} – từ chối: ngoài giờ ca làm", "err"
    t = (a.get("ts") or "T")[11:16]
    if a.get("duplicate"):
        return f"{name} – đã chấm lúc {t}", "info"
    st = a.get("status", "")
    tone = "warn" if st in ("LATE", "EARLY_LEAVE") else "ok"
    extra = f" {a['minutes_off']} phút" if a.get("minutes_off") else ""
    return f"{name} – {KIND_VI.get(a.get('kind'), '')} {t} · {STATUS_VI.get(st, st)}{extra}", tone


GUIDE_COLORS = {
    "idle": (226, 232, 240),
    "align": (245, 158, 11),
    "challenge": (59, 130, 246),
    "ok": (16, 185, 129),
    "spoof": (239, 68, 68),
}


def draw_face_guide_pil(pil_img, state: str = "align"):
    """Vẽ lớp phủ khung oval định vị khuôn mặt và 4 góc lên ảnh PIL RGB."""
    from PIL import Image, ImageDraw

    w, h = pil_img.size
    if w < 40 or h < 40:
        return pil_img
    base = pil_img.convert("RGBA")
    overlay = Image.new("RGBA", (w, h), (2, 6, 23, 115))
    mask_draw = ImageDraw.Draw(overlay)
    rx, ry = int(w * 0.23), int(h * 0.36)
    cx, cy = w // 2, int(h * 0.48)
    box = (cx - rx, cy - ry, cx + rx, cy + ry)
    mask_draw.ellipse(box, fill=(0, 0, 0, 0))
    composed = Image.alpha_composite(base, overlay)

    draw = ImageDraw.Draw(composed)
    rgb = GUIDE_COLORS.get(state, GUIDE_COLORS["align"])
    draw.ellipse(box, outline=(*rgb, 235), width=3)
    # 4 góc định vị
    cl = max(14, min(w, h) // 16)
    x0, y0, x1, y1 = box[0] - 10, box[1] - 10, box[2] + 10, box[3] + 10
    for pts in (
        [(x0, y0 + cl), (x0, y0), (x0 + cl, y0)],
        [(x1 - cl, y0), (x1, y0), (x1, y0 + cl)],
        [(x0, y1 - cl), (x0, y1), (x0 + cl, y1)],
        [(x1 - cl, y1), (x1, y1), (x1 - cl, y1)],
    ):
        draw.line(pts, fill=(*rgb, 255), width=3)
    return composed.convert("RGB")


def employee_row(e: dict) -> tuple:
    return (e["code"], e["name"], e.get("department", ""), e.get("position", ""),
            e.get("faces", 0), "Đang làm" if e.get("active", 1) else "Nghỉ")


def validate_employee(data: dict) -> dict:
    errs = {}
    if not data.get("code", "").strip():
        errs["code"] = "Bắt buộc"
    if not data.get("name", "").strip():
        errs["name"] = "Bắt buộc"
    email = data.get("email", "")
    if email and ("@" not in email or "." not in email.split("@")[-1]):
        errs["email"] = "Email sai"
    return errs


def scale_to_fit(w: int, h: int, max_w: int, max_h: int) -> tuple[int, int]:
    if w <= 0 or h <= 0:
        return max_w, max_h
    r = min(max_w / w, max_h / h)
    return max(1, int(w * r)), max(1, int(h * r))


# ===================== v2: quản lý nhân viên =====================
LEAVE_VI = {"ANNUAL": "Phép năm", "SICK": "Ốm", "PERSONAL": "Việc riêng", "UNPAID": "Không lương"}
LEAVE_STATUS_VI = {"PENDING": "Chờ duyệt", "APPROVED": "Đã duyệt", "REJECTED": "Từ chối", "CANCELLED": "Đã huỷ"}
ACCESS_VI = {"GRANTED": "Mở cửa", "DENIED": "Từ chối", "NEED_PIN": "Chờ PIN", "NEED_FACE": "Chờ mặt", "FORCED": "CẠY CỬA"}
DESKTOP_ROLES = ("ADMIN",)


def money(n) -> str:
    """12500000 -> '12.500.000'"""
    v = int(round(float(n or 0)))
    return ("-" if v < 0 else "") + f"{abs(v):,}".replace(",", ".")


def leave_row(l: dict) -> tuple:
    return (l["code"], l["name"], LEAVE_VI.get(l["type"], l["type"]), l["day_from"], l["day_to"],
            l["days"], l.get("reason", ""), LEAVE_STATUS_VI.get(l["status"], l["status"]))


def payroll_row(p: dict) -> tuple:
    return (p["code"], p["name"], p["days_present"], p["paid_leave"], p["absent"], p["late_minutes"],
            money(p["base_salary"]), money(p["allowance"]), money(-p["late_penalty"]), money(p["net_salary"]))


def access_row(a: dict) -> tuple:
    return (a["ts"].replace("T", " "), a.get("zone") or a.get("device_id", ""), a.get("name") or "?",
            a.get("uid", ""), a.get("method", ""), ACCESS_VI.get(a["result"], a["result"]), a.get("reason", ""))


def login_error(user: dict | None) -> str:
    """Hệ thống chỉ dành cho tài khoản Quản trị viên."""
    if not user:
        return "Chưa đăng nhập"
    if user.get("role") not in DESKTOP_ROLES:
        return "Hệ thống chỉ dành cho tài khoản Quản trị viên."
    return ""
