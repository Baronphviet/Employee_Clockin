# 0.3. Đặc tả yêu cầu (SRS rút gọn)

## Tác nhân
Nhân viên · Quản trị/Nhân sự · Bảo vệ/Lễ tân (kiosk) · Thiết bị ESP32-CAM · IoT platform

## Yêu cầu chức năng
| Mã | Yêu cầu | Phần thực hiện |
|---|---|---|
| FR-01 | Thiết bị chụp ảnh JPEG 640×480 và bật flash khi thiếu sáng | Firmware |
| FR-02 | Chỉ chụp khi PIR phát hiện người hoặc bấm nút; tối thiểu 2,5 s giữa hai lần | Firmware |
| FR-03 | Ảnh gửi kèm header 16 byte (CRC-16) + API key; server từ chối gói sai | Firmware, Server, att_codec |
| FR-04 | Phát hiện khuôn mặt, chọn mặt lớn nhất, trích vector 128 chiều | AI |
| FR-05 | Nhận diện 1–N theo cosine ≥ ngưỡng (mặc định 0,40); mỗi người có thể nhiều mẫu | AI |
| FR-06 | Đánh giá chất lượng ảnh (độ sáng 40–230, mặt ≥ 60 px), báo khi đăng ký | AI |
| FR-07 | Lần quét đầu trong ngày = VÀO, sau đó = RA; chống trùng 60 s; VÀO sau `giờ vào ca + grace` = muộn (số phút tính từ giờ vào ca); RA trước giờ tan ca = về sớm | Server, att_codec |
| FR-08 | CRUD nhân viên (mã duy nhất), bật/tắt hoạt động; đăng ký/xoá mẫu khuôn mặt | Web, Desktop |
| FR-09 | Bảng công lọc theo ngày/nhân viên, xuất CSV mở được bằng Excel (UTF-8 BOM) | Web, Desktop |
| FR-10 | Báo cáo ngày (có mặt/muộn/vắng) và tháng (ngày công, lần muộn, phút muộn, về sớm); trạng thái thiết bị | Web, Desktop, App |
| FR-11 | Đẩy sự kiện chấm công, mặt lạ lên ThingsBoard qua MQTT; tự gửi lại khi kết nối lại | Server IoT |
| FR-12 | Nhân viên xem công của mình và tự chấm công qua app điện thoại | App |

## Yêu cầu phi chức năng
| Mã | Yêu cầu |
|---|---|
| NFR-01 | Thời gian nhận diện ≤ 1 s/ảnh trên CPU laptop phổ thông |
| NFR-02 | Ảnh từ ESP32 ≤ 60 KB để gửi nhanh qua WiFi |
| NFR-03 | Thiết bị tự kết nối lại WiFi, gửi lại tối đa 3 lần, watchdog 30 s |
| NFR-04 | Chạy được trên Windows 10/11 chỉ với Python 3.9+; không cần GPU |
| NFR-05 | Thiết bị phải có API key; không mở cổng chỉnh cấu hình camera từ xa |
| NFR-06 | Giao diện tiếng Việt; Web/App chạy trên Chrome/Edge/Safari di động |
| NFR-07 | Mỗi phần có unit test; toàn bộ test chạy bằng một lệnh |

## Use case chính
```mermaid
flowchart LR
  NV((Nhân viên)) --- UC1[Chấm công tại cửa]
  NV --- UC2[Xem công trên app]
  NV --- UC3[Tự chấm công bằng điện thoại]
  QT((Quản trị)) --- UC4[Quản lý nhân viên]
  QT --- UC5[Đăng ký khuôn mặt]
  QT --- UC6[Xem bảng công / xuất Excel]
  QT --- UC7[Xem báo cáo tháng]
  QT --- UC8[Giám sát thiết bị & IoT]
  BV((Bảo vệ)) --- UC9[Kiosk chấm công trên desktop]
  TB((ThingsBoard)) --- UC10[Nhận telemetry, cảnh báo]
```
