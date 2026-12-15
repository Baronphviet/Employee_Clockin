"""Đóng gói Folder nộp bài môn Hệ thống nhúng theo đúng cấu trúc yêu cầu:

submission/
├── README_NOP_BAI.md
├── 01_Bao_Cao/
│   ├── Word/          (Khung trống chờ biểu mẫu báo cáo Word)
│   └── Slides/        (Khung trống chờ biểu mẫu Slides)
└── 02_San_Pham/
    ├── Tai_Lieu/      (Mô tả chương trình, Thiết kế, Triển khai & Kiểm thử, Hướng dẫn sử dụng)
    └── San_Pham/
        ├── Code/             (Bản sao mã nguồn sạch)
        ├── Thiet_Ke_Wokwi/   (File thiết kế mạch Wokwi: ESP32-CAM + Trạm RFID/OLED)
        └── San_Pham_Thuc_Te/ (Hướng dẫn đấu nối & nạp mạch thực tế nếu mượn thiết bị khoa)

Chạy: python scripts/package_submission.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission"

IGNORE_DIRS = {
    ".git", ".venv", "__pycache__", ".pytest_cache", ".tmp", ".pipcache",
    "node_modules", "submission", "_update", "build", ".dart_tool",
}
IGNORE_FILES = {"secret.key", "setup_log.txt"}
IGNORE_EXTS = {".db", ".pyc", ".pyo"}


def _copy_clean_tree(src: Path, dst: Path) -> None:
    for item in src.iterdir():
        if item.name in IGNORE_DIRS or item.name in IGNORE_FILES:
            continue
        if item.is_dir():
            _copy_clean_tree(item, dst / item.name)
        elif item.suffix.lower() not in IGNORE_EXTS:
            # Không đóng gói ảnh cá nhân ngoài ảnh minh họa docs/images
            if item.suffix.lower() in {".jpg", ".jpeg"} and "docs" not in item.parts:
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dst / item.name)


def _merge_docs(paths: list[Path], target: Path, title: str) -> None:
    parts = [f"# {title}\n"]
    for p in paths:
        if p.exists():
            parts.append(f"\n---\n<!-- Nguồn: {p.relative_to(ROOT)} -->\n\n" + p.read_text(encoding="utf-8"))
    target.write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)

    # 1. Khung trống Báo cáo (Word + Slides)
    word_dir = OUT / "01_Bao_Cao" / "Word"
    slides_dir = OUT / "01_Bao_Cao" / "Slides"
    word_dir.mkdir(parents=True, exist_ok=True)
    slides_dir.mkdir(parents=True, exist_ok=True)
    (word_dir / "README.md").write_text(
        "# Thư mục Báo cáo Word\n\nĐặt file báo cáo `.docx` theo biểu mẫu của giảng viên tại thư mục này.\n",
        encoding="utf-8",
    )
    (slides_dir / "README.md").write_text(
        "# Thư mục Slide thuyết trình\n\nĐặt file thuyết trình `.pptx` theo biểu mẫu của giảng viên tại thư mục này.\n",
        encoding="utf-8",
    )

    # 2. Tài liệu sản phẩm (4 nhóm theo yêu cầu môn học)
    tl_dir = OUT / "02_San_Pham" / "Tai_Lieu"
    tl_dir.mkdir(parents=True, exist_ok=True)
    _merge_docs(
        [
            ROOT / "docs/00-tong-quan/01-gioi-thieu.md",
            ROOT / "docs/00-tong-quan/03-dac-ta-yeu-cau.md",
            ROOT / "docs/01-desktop/01-mo-ta.md",
            ROOT / "docs/02-app/01-mo-ta.md",
            ROOT / "docs/03-web/01-mo-ta.md",
            ROOT / "docs/04-ai/01-mo-ta.md",
            ROOT / "docs/12-quan-ly-nhan-vien/01-mo-ta.md",
        ],
        tl_dir / "01_Mo_Ta_Chuong_Trinh.md",
        "Mô tả chương trình FaceAttend-IoT",
    )
    _merge_docs(
        [
            ROOT / "docs/00-tong-quan/02-kien-truc.md",
            ROOT / "docs/00-tong-quan/04-csdl-va-api.md",
            ROOT / "docs/01-desktop/02-thiet-ke.md",
            ROOT / "docs/02-app/02-thiet-ke.md",
            ROOT / "docs/03-web/02-thiet-ke.md",
            ROOT / "docs/04-ai/02-thiet-ke.md",
            ROOT / "docs/04-ai/05-chong-gia-mao-liveness.md",
            ROOT / "docs/12-quan-ly-nhan-vien/02-thiet-ke.md",
        ],
        tl_dir / "02_Thiet_Ke_He_Thong.md",
        "Thiết kế hệ thống FaceAttend-IoT",
    )
    _merge_docs(
        [
            ROOT / "docs/01-desktop/03-trien-khai.md",
            ROOT / "docs/02-app/03-trien-khai.md",
            ROOT / "docs/03-web/03-trien-khai.md",
            ROOT / "docs/04-ai/03-trien-khai.md",
            ROOT / "docs/07-iot-platform/README.md",
            ROOT / "docs/08-firmware-esp32cam/README.md",
            ROOT / "docs/10-bao-cao-kiem-thu.md",
        ],
        tl_dir / "03_Trien_Khai_Va_Kiem_Thu.md",
        "Triển khai & Kiểm thử FaceAttend-IoT",
    )
    _merge_docs(
        [
            ROOT / "HUONG_DAN_SU_DUNG.md",
            ROOT / "README.md",
            ROOT / "docs/11-mo-phong-phan-cung/README.md",
            ROOT / "docs/12-quan-ly-nhan-vien/04-kiem-thu.md",
        ],
        tl_dir / "04_Huong_Dan_Su_Dung.md",
        "Hướng dẫn cài đặt & sử dụng FaceAttend-IoT",
    )

    # 3. Sản phẩm: Code sạch
    code_dir = OUT / "02_San_Pham" / "San_Pham" / "Code"
    code_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("server", "web", "desktop", "firmware", "iot", "reverse-engineering", "scripts", "design-system"):
        if (ROOT / sub).exists():
            _copy_clean_tree(ROOT / sub, code_dir / sub)
    for f in ("README.md", "HUONG_DAN_SU_DUNG.md", "requirements.txt", "pytest.ini", "run_server.bat", "run_desktop.bat", "run_tests.bat", "setup.bat"):
        if (ROOT / f).exists():
            shutil.copy2(ROOT / f, code_dir / f)

    # 4. File thiết kế Wokwi
    wokwi_dir = OUT / "02_San_Pham" / "San_Pham" / "Thiet_Ke_Wokwi"
    shutil.copytree(ROOT / "firmware" / "wokwi", wokwi_dir / "01_ESP32_CAM_Wokwi")
    shutil.copytree(ROOT / "firmware" / "station", wokwi_dir / "02_Tram_RFID_OLED_Wokwi")
    (wokwi_dir / "HUONG_DAN_WOKWI.md").write_text(
        "# Hướng dẫn chạy mô phỏng phần cứng trên Wokwi\n\n"
        "1. **Mạch ESP32-CAM** (`01_ESP32_CAM_Wokwi/`): mở `diagram.json` + `sketch.ino` trên wokwi.com.\n"
        "2. **Mạch Trạm RFID + OLED + Keypad + Relay** (`02_Tram_RFID_OLED_Wokwi/`): mở `diagram.json` + `sketch.ino`.\n"
        "3. Chạy server Python tại máy local (`uvicorn asgi:app --host 0.0.0.0 --port 8000`) và chạy `run_wokwi_bridge.bat` (hoặc `python firmware/simulator/wokwi_bridge.py`) để kết nối Wokwi với server.\n",
        encoding="utf-8",
    )

    # 5. Sản phẩm thực tế (hướng dẫn đấu nối khi mượn mạch khoa)
    hw_dir = OUT / "02_San_Pham" / "San_Pham" / "San_Pham_Thuc_Te"
    hw_dir.mkdir(parents=True, exist_ok=True)
    (hw_dir / "HUONG_DAN_MACH_THUC_TE.md").write_text(
        "# Hướng dẫn triển khai trên phần cứng thực tế (ESP32-CAM & ESP32 + RC522)\n\n"
        "## 1. Bo mạch Camera (AI-Thinker ESP32-CAM)\n"
        "- Nạp `Code/firmware/esp32cam/FaceAttendCam/FaceAttendCam.ino` qua mạch nạp USB-TTL (CH340/FT232).\n"
        "- Nối GPIO0 xuống GND khi nạp, rút GPIO0 sau khi nạp xong và bấm Reset.\n"
        "- Cấu hình Wi-Fi SSID/Password và IP server FastAPI (`http://<IP_MAY_TINH>:8000/api/devices/esp32cam-01/frame`).\n\n"
        "## 2. Trạm kiểm soát cửa (ESP32 DevKit + MFRC522 + OLED SSD1306 + Keypad 4x4 + Relay 5V)\n"
        "- **MFRC522 (SPI)**: SDA/SS -> GPIO 5, SCK -> GPIO 18, MOSI -> GPIO 23, MISO -> GPIO 19, RST -> GPIO 27, 3.3V & GND.\n"
        "- **OLED SSD1306 (I2C)**: SDA -> GPIO 21, SCL -> GPIO 22, VCC -> 3.3V.\n"
        "- **Relay khóa cửa**: IN -> GPIO 26, VCC -> 5V, GND chung.\n"
        "- Tham khảo sơ đồ chân chi tiết trong `Thiet_Ke_Wokwi/02_Tram_RFID_OLED_Wokwi/diagram.json`.\n",
        encoding="utf-8",
    )

    (OUT / "README_NOP_BAI.md").write_text(
        "# Folder Nộp Bài Môn Hệ Thống Nhúng — FaceAttend-IoT\n\n"
        "- `01_Bao_Cao/Word/`: Chứa file Báo cáo Word (`.docx`) theo biểu mẫu học phần.\n"
        "- `01_Bao_Cao/Slides/`: Chứa file Slide thuyết trình (`.pptx`).\n"
        "- `02_San_Pham/Tai_Lieu/`: Tài liệu mô tả chương trình, thiết kế, triển khai/kiểm thử và hướng dẫn sử dụng.\n"
        "- `02_San_Pham/San_Pham/Code/`: Mã nguồn đầy đủ.\n"
        "- `02_San_Pham/San_Pham/Thiet_Ke_Wokwi/`: File thiết kế mạch Wokwi (ESP32-CAM & Trạm RFID).\n"
        "- `02_San_Pham/San_Pham/San_Pham_Thuc_Te/`: Hướng dẫn đấu nối phần cứng thực tế.\n",
        encoding="utf-8",
    )
    print(f"Đã đóng gói thành công thư mục nộp bài tại: {OUT}")


if __name__ == "__main__":
    main()
