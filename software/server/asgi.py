"""Điểm vào ASGI: chạy `python -m uvicorn asgi:app --host 0.0.0.0 --port 8000` trong thư mục server/."""
from app.main import create_app

app = create_app()
