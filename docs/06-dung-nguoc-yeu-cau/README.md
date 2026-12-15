# 6. Dựng ngược yêu cầu chức năng từ mã nguồn mở

**Mục tiêu:** từ mã nguồn mở lấy trên GitHub, suy ngược ra *phần mềm đó đáp ứng những yêu cầu chức năng nào*. Kết quả dùng để quyết định giữ gì, bỏ gì và phải viết thêm gì cho đề tài chấm công.

**Phương pháp:**
1. Liệt kê điểm vào: endpoint HTTP, hàm public, tham số cấu hình.
2. Với mỗi điểm vào, đọc mã xử lý để biết *đầu vào → xử lý → đầu ra*.
3. Phát biểu lại thành yêu cầu chức năng dạng "Hệ thống phải…" (mã UR = Upstream Requirement).
4. Đối chiếu với nhu cầu đề tài: Giữ / Bỏ / Mở rộng, rồi truy vết sang yêu cầu của hệ thống (FR-xx trong `00-tong-quan/03-dac-ta-yeu-cau.md`).

---

## 6.1. Nguồn 1: `espressif/arduino-esp32`, ví dụ **CameraWebServer**
Đường dẫn: `libraries/ESP32/examples/Camera/CameraWebServer` (commit `d6b3940`, giấy phép LGPL-2.1). Bản gốc lưu tại `third_party/upstream_CameraWebServer/`.

### Điểm vào tìm thấy (`app_httpd.cpp`, hàm `startCameraServer`)
| URI | Handler | Dựng ngược hành vi |
|---|---|---|
| `/` | `index_handler` | Trả trang HTML nén gzip (`camera_index.h`), chọn theo model sensor (OV2640/OV3660/OV5640) |
| `/capture` | `capture_handler` | Chụp 1 khung (`esp_camera_fb_get`), trả `image/jpeg`; nếu sensor không ra JPEG thì chuyển đổi `frame2jpg` |
| `/stream` | `stream_handler` | Luồng MJPEG `multipart/x-mixed-replace`, đo FPS trung bình |
| `/control?var=&val=` | `cmd_handler` | Đổi ~25 tham số sensor: `framesize, quality, brightness, contrast, saturation, awb, agc, aec, hmirror, vflip, led_intensity`… |
| `/status` | `status_handler` | JSON toàn bộ trạng thái sensor |
| `/bmp` | `bmp_handler` | Ảnh BMP thô |
| `/xclk, /reg, /greg, /pll, /resolution` | handler tương ứng | Tinh chỉnh tần số clock, thanh ghi sensor, cửa sổ ảnh (dùng cho nhà phát triển) |

Từ `CameraWebServer.ino`: khởi tạo camera theo bảng chân `camera_pins.h`; nếu có PSRAM thì dùng UXGA, chất lượng 10, 2 frame buffer; không có PSRAM thì SVGA trong DRAM. Có chế độ `PIXFORMAT_RGB565 + 240x240` (comment *"for face detection/recognition"*). Kết nối WiFi STA và in IP ra Serial.

### Yêu cầu chức năng dựng ngược được
| Mã | Yêu cầu (dựng ngược) | Quyết định cho đề tài | Truy vết |
|---|---|---|---|
| UR-C1 | Thiết bị phải khởi tạo camera theo cấu hình chân của từng loại bo mạch | **Giữ** (`camera_pins.h`, chọn AI-Thinker) | FR-01 |
| UR-C2 | Thiết bị phải tự chọn độ phân giải/bộ đệm theo việc có PSRAM | **Giữ, chỉnh** VGA 640×480 cho vừa AI và băng thông | FR-01, NFR-02 |
| UR-C3 | Phải cung cấp ảnh tĩnh JPEG theo yêu cầu (`/capture`) | **Giữ** để debug | FR-01 |
| UR-C4 | Phải phát luồng video MJPEG (`/stream`) | **Bỏ**: tốn băng thông và CPU, chấm công chỉ cần ảnh khi có người | – |
| UR-C5 | Cho phép chỉnh tham số ảnh từ xa (`/control`) | **Bỏ** khỏi bản chạy thật (rủi ro bảo mật); chỉ đặt độ sáng/AWB cố định khi khởi động | NFR-05 |
| UR-C6 | Báo trạng thái thiết bị dạng JSON (`/status`) | **Mở rộng**: trả IP, RSSI, số ảnh gửi/lỗi, heap, kết quả gần nhất | FR-10 |
| UR-C7 | Kết nối WiFi STA | **Mở rộng**: tự kết nối lại, watchdog, gửi lại tối đa 3 lần | NFR-03 |
| UR-C8 | (ngầm) Thiết bị chỉ **phục vụ** ảnh, không chủ động gửi đi | **Đảo ngược**: thiết bị chủ động POST ảnh khi PIR/nút kích hoạt, kèm header att_codec | FR-02, FR-03 |
| UR-C9 | (ngầm) Không có xác thực | **Bổ sung** API key thiết bị + CRC header | NFR-05 |

---

## 6.2. Nguồn 2: `opencv/opencv_zoo`, model **YuNet** và **SFace**
Đường dẫn: `models/face_detection_yunet` (MIT) và `models/face_recognition_sface` (Apache-2.0), commit `48b10fa`. Bản sao `yunet.py`, `sface.py` lưu ở `third_party/opencv_zoo/`.

### Điểm vào và hành vi
| Thành phần | Hàm public | Dựng ngược |
|---|---|---|
| `YuNet.__init__(modelPath, inputSize=[320,320], confThreshold=0.6, nmsThreshold=0.3, topK=5000)` | tạo `cv.FaceDetectorYN` | Phát hiện mặt với ngưỡng tin cậy và NMS cấu hình được |
| `YuNet.setInputSize`, `infer(image)` | trả mảng N×15 | Mỗi mặt: hộp (x,y,w,h), 5 điểm mốc (2 mắt, mũi, 2 khoé miệng), điểm tin cậy; trả mảng rỗng nếu không có mặt |
| `SFace.__init__(modelPath, disType=0)` | tạo `cv.FaceRecognizerSF` | Chọn độ đo cosine (0) hoặc L2 (1) |
| `SFace.infer(image, bbox)` | `alignCrop` + `feature` | Căn chỉnh mặt theo 5 điểm mốc rồi trích **vector 128 chiều** |
| `SFace.match(img1, face1, img2, face2)` | so 2 ảnh | Ngưỡng cosine **0.363**, L2 **1.128**; trả (điểm, 0/1) |

### Yêu cầu chức năng dựng ngược được
| Mã | Yêu cầu (dựng ngược) | Quyết định | Truy vết |
|---|---|---|---|
| UR-Z1 | Phát hiện tất cả khuôn mặt trong ảnh kèm điểm mốc | **Giữ**, phát triển thêm: chọn mặt **lớn nhất** (người đứng gần thiết bị) | FR-04 |
| UR-Z2 | Trích đặc trưng sau khi căn chỉnh mặt | **Giữ** | FR-04 |
| UR-Z3 | So khớp **1–1** giữa hai ảnh | **Mở rộng thành 1–N**: `FaceMatcher` so một vector với toàn bộ CSDL bằng một phép nhân ma trận, nhiều mẫu cho mỗi người, lấy điểm cao nhất theo từng người | FR-05 |
| UR-Z4 | Ngưỡng cố định 0.363 | **Chỉnh**: mặc định 0.40 (chặt hơn, giảm nhận nhầm), cấu hình qua `FA_THRESHOLD` | NFR-01 |
| UR-Z5 | (ngầm) Không đánh giá chất lượng ảnh | **Bổ sung** `image_quality`: độ sáng, kích thước mặt tối thiểu 60px | FR-06 |
| UR-Z6 | (ngầm) Không lưu trữ danh tính | **Bổ sung** CSDL nhân viên + bảng `face_embeddings` | FR-08 |

---

## 6.3. Ma trận truy vết tổng hợp
| Yêu cầu hệ thống | Nguồn mở gốc | Phần viết mới |
|---|---|---|
| FR-01 Chụp ảnh tại thiết bị | UR-C1, C2, C3 | Chọn VGA, bật flash khi tối |
| FR-02 Kích hoạt bằng PIR/nút | – | Viết mới |
| FR-03 Gửi ảnh có header toàn vẹn | (đảo UR-C8) | att_codec + HTTP POST |
| FR-04 Phát hiện và trích đặc trưng | UR-Z1, Z2 | Chọn mặt lớn nhất |
| FR-05 Nhận diện 1–N | UR-Z3 | FaceMatcher |
| FR-06 Kiểm tra chất lượng | – | Viết mới |
| FR-07 Phân loại chấm công | – | att_classify (mã máy) |
| FR-08…FR-12 Quản lý NV, báo cáo, IoT, giao diện | – | Viết mới toàn bộ |

**Kết luận:** mã nguồn mở đáp ứng khoảng 30% yêu cầu (thu ảnh và AI lõi). 70% còn lại là nghiệp vụ chấm công, quản lý, IoT và giao diện, do nhóm phát triển thêm.
