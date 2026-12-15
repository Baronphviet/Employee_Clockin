# 0.2. Kiến trúc tổng thể

```mermaid
flowchart TB
  subgraph Edge["Thiết bị biên (nhúng)"]
    PIR[PIR HC-SR501] --> ESP[ESP32-CAM<br/>FaceAttendCam.ino<br/>att_codec]
    BTN[Nút nhấn] --> ESP
    ESP --> LED[LED xanh/đỏ + còi]
    SIM[Giả lập ESP32<br/>esp32_sim.py] -.thay thế khi chưa có mạch.-> API
  end
  ESP -- "HTTP POST JPEG<br/>X-FA-Packet + X-Api-Key" --> API
  subgraph Server["Server FaceAttend (Python FastAPI)"]
    API[REST API /api/*] --> ATT[AttendanceService]
    API --> AI[FaceEngine<br/>YuNet + SFace]
    AI --> MATCH[FaceMatcher 1-N]
    ATT --> CODEC[libattcodec<br/>mã máy qua ctypes]
    API --> DB[(SQLite)]
    API --> IOT[IoTPublisher MQTT]
  end
  IOT -- "MQTT v1/devices/me/telemetry" --> TB[ThingsBoard CE<br/>dashboard, rule chain, cảnh báo]
  WEB[Web quản trị /web] --> API
  APP[App nhân viên PWA /m] --> API
  DESK[Desktop Tkinter] --> API
```

## Các quyết định chính (chi tiết trong `.ai/decisions/`)
| ADR | Quyết định | Lý do |
|---|---|---|
| 001 | Nhận diện chạy trên **server**, ESP32 chỉ chụp và gửi | ESP32 có 520KB SRAM, không chạy nổi SFace (37MB); server cho độ chính xác cao hơn và cập nhật model dễ |
| 002 | **YuNet + SFace** (OpenCV Zoo) thay cho `face_recognition`/dlib | Chỉ cần `opencv-python`, không phải biên dịch dlib trên Windows; YuNet nhanh trên CPU |
| 003 | **SQLite** | Không phải cài DB server, một file duy nhất, đủ cho vài trăm nhân viên |
| 004 | **Một API dùng chung** cho Desktop/App/Web | Logic nghiệp vụ chỉ có một chỗ; 3 giao diện là client mỏng |
| 005 | **ThingsBoard CE** qua MQTT, có chế độ offline | IoT platform mã nguồn mở phổ biến; server vẫn chạy khi chưa dựng platform |
| 006 | Module **att_codec** viết bằng C, dùng chung firmware và server | Cùng một logic ở cả hai đầu; là đối tượng cho phần kỹ nghệ ngược |

## Luồng chấm công
```mermaid
sequenceDiagram
  actor NV as Nhân viên
  participant ESP as ESP32-CAM
  participant S as Server
  participant TB as ThingsBoard
  NV->>ESP: đi tới cửa (PIR kích hoạt)
  ESP->>ESP: chụp JPEG VGA, att_pack_header
  ESP->>S: POST /api/devices/esp32cam-01/frame
  S->>S: kiểm tra key + header, YuNet phát hiện, SFace trích vector, so khớp 1-N
  S->>S: IN/OUT, chống trùng 60s, att_classify
  S->>TB: telemetry {event, employee_code, status...}
  S-->>ESP: {"led":"green","name":"...","status":"ON_TIME"}
  ESP-->>NV: LED xanh + bíp
```
