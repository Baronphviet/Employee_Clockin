# 10. Báo cáo kiểm thử

Ngày chạy: 13/12/2026 (bản 2 – quản lý nhân viên) · Môi trường: Linux x86-64, Python 3.13, OpenCV 5.0, Node 22 · Lệnh: `python -m pytest`, `node --test`, `bash reverse-engineering/build.sh`

## Tổng hợp

| Bộ kiểm thử | Phần | Số ca | Đạt |
|---|---|---|---|
| `server/tests/test_api.py` | Web/App/Desktop ↔ API | 9 | 9 |
| `server/tests/test_api_v2.py` | API quản lý nhân viên (phân quyền, phép, lương, trạm) | 11 | 11 |
| `server/tests/test_auth.py` | Đăng nhập, token, phân quyền | 6 | 6 |
| `server/tests/test_hr.py` | Ca, nghỉ phép, bảng lương | 8 | 8 |
| `server/tests/test_access.py` | Kiểm soát ra vào RFID/PIN/khuôn mặt | 11 | 11 |
| `server/tests/test_attcodec.py` | att_codec (server) | 4 | 4 |
| `server/tests/test_attendance.py` | Nghiệp vụ chấm công | 8 | 8 |
| `server/tests/test_db.py` | CSDL | 5 | 5 |
| `server/tests/test_face_engine_real.py` | AI (model thật) | 2 | 2 |
| `server/tests/test_iot.py` | IoT | 3 | 3 |
| `server/tests/test_iot_mqtt_e2e.py` | IoT (MQTT thật) | 1 | 1 |
| `server/tests/test_matcher.py` | AI (so khớp, chất lượng) | 8 | 8 |
| `desktop/tests/test_client.py` | Desktop (API client + đăng nhập) | 7 | 7 |
| `desktop/tests/test_logic.py` | Desktop (logic) | 7 | 7 |
| `firmware/tests/test_simulator.py` | Firmware (giả lập dòng lệnh) | 3 | 3 |
| `firmware/tests/test_wokwi.py` | Mô phỏng Wokwi + bridge | 7 | 7 |
| `firmware/tests/test_station.py` | Trạm RFID: sơ đồ chân + bridge trạm | 12 | 12 |
| `reverse-engineering/tests/test_differential.py` | Kỹ nghệ ngược (vi sai Python) | 5 | 5 |
| `web/tests/utils.test.js` | Web (JS) | 6 | 6 |
| `web/tests/attcodec.test.js` | Bo mạch ảo: att_codec JS | 4 | 4 |
| `web/tests/devicesim.test.js` | Bo mạch ảo: mô hình firmware | 7 | 7 |
| `web/tests/hr.test.js` | Web: hàm quản lý nhân viên | 6 | 6 |
| `web/tests/stationsim.test.js` | Trạm ảo: máy trạng thái firmware | 9 | 9 |
| `mobile/tests/mobile.test.js` | App (JS) | 5 | 5 |
| `reverse-engineering/tests/test_att_codec.c` | att_codec C (firmware) | 16 | 16 |
| `reverse-engineering/tests/test_recon_c.c` | Vi sai mã máy ↔ C tái tạo | 62 880 trường hợp | 0 sai khác |
| **Tổng** | | **170 ca unit test + 62 880 ca vi sai** | **100%** |

App Flutter có thêm 23 test Dart (`mobile_flutter/test`): `flutter analyze` và `flutter test` đều đạt trên GitHub Actions ngày 13/12/2026 (lần chạy 49053181386), và file APK 1.0.2 build thành công. Chi tiết các ca của bản 2 ở [docs/12 · kiểm thử](12-quan-ly-nhan-vien/04-kiem-thu.md).

**Chạy lại trên máy Windows của nhóm** (Python 3.9.9, `D:\FaceAttend-IoT`, `run_tests.bat`, 12/12/2026): 58 đạt, 1 bỏ qua (MQTT e2e cần `amqtt`). Đây là lần chạy trước khi thêm mô phỏng; module mã máy `attcodec.dll` được nạp native.

Chạy lại với `ATTCODEC_FORCE_PY=1` (ép dùng bản Python tái tạo thay cho mã máy): toàn bộ test server đều đạt, tức hệ thống vẫn đúng khi không nạp được DLL.

## Chi tiết từng ca (pytest)

**server/tests/test_api.py**  
`test_health` ✔, `test_employee_crud_and_validation` ✔, `test_enroll_and_recognize` ✔, `test_enroll_no_face_and_bad_image` ✔, `test_unknown_face` ✔, `test_device_frame_with_packet` ✔, `test_device_frame_rejects_bad_key_and_bad_packet` ✔, `test_manual_attendance_reports_and_csv` ✔, `test_static_pages_served` ✔

**server/tests/test_attcodec.py**  
`test_crc_known_vector` ✔, `test_pack_unpack_roundtrip` ✔, `test_unpack_errors` ✔, `test_classify_matches_python` ✔

**server/tests/test_attendance.py**  
`test_first_scan_is_in_on_time` ✔, `test_late_checkin` ✔, `test_duplicate_within_cooldown` ✔, `test_second_scan_is_out_and_early_leave` ✔, `test_out_after_shift_normal` ✔, `test_new_day_resets_to_in` ✔, `test_daily_summary` ✔, `test_monthly_report` ✔

**server/tests/test_db.py**  
`test_crud_employee` ✔, `test_unique_code` ✔, `test_embeddings_roundtrip_and_cascade` ✔, `test_inactive_employee_excluded_from_matching` ✔, `test_device_touch_counts_frames` ✔

**server/tests/test_face_engine_real.py**  
`test_no_face_on_blank_image` ✔, `test_missing_model_dir_raises` ✔

**server/tests/test_iot.py**  
`test_offline_mode_buffers_events` ✔, `test_publish_after_connect_flushes_pending` ✔, `test_to_telemetry_drops_nested` ✔

**server/tests/test_iot_mqtt_e2e.py**  
`test_publish_reaches_subscriber` ✔

**server/tests/test_matcher.py**  
`test_empty_matcher_rejects` ✔, `test_match_same_person_accepted` ✔, `test_unknown_person_rejected` ✔, `test_multiple_samples_per_employee_take_max` ✔, `test_normalize_zero_vector_safe` ✔, `test_threshold_boundary` ✔, `test_decode_image_invalid_returns_none` ✔, `test_image_quality_dark_and_small_face` ✔

**desktop/tests/test_client.py**  
`test_health_and_list` ✔, `test_create_sends_json` ✔, `test_recognize_multipart_and_params` ✔, `test_http_error_detail` ✔, `test_csv_text_and_connection_error` ✔, `test_encode_multipart` ✔

**desktop/tests/test_logic.py**  
`test_throttle_interval_and_busy` ✔, `test_format_result_cases` ✔, `test_employee_row` ✔, `test_validate_employee` ✔, `test_scale_to_fit` ✔

**firmware/tests/test_simulator.py**  
`test_request_has_valid_packet` ✔, `test_corrupt_packet_fails_crc` ✔, `test_led_symbol` ✔

**firmware/tests/test_wokwi.py**  
`test_sketch_pins_match_real_firmware` ✔, `test_diagram_wiring_matches_sketch` ✔, `test_sample_jpeg_is_valid_and_fits_mqtt_buffer` ✔, `test_trigger_uses_webcam_and_repacks_header` ✔, `test_frame_forwarded_unchanged` ✔, `test_bad_packets_and_no_camera` ✔, `test_server_error_maps_to_red` ✔

**reverse-engineering/tests/test_differential.py**  
`test_crc16_random` ✔, `test_pack_header_random` ✔, `test_unpack_mutations` ✔, `test_unpack_ex_short_buffers` ✔, `test_classify_exhaustive` ✔

## Hiệu năng AI (đo trên CPU 2 nhân, ảnh 640×480)

| Bước | Thời gian |
|---|---|
| YuNet phát hiện | ≈ 11 ms |
| SFace trích đặc trưng | ≈ 11 ms |
| So khớp 5 000 mẫu | ≈ 0,16 ms |

## Kiểm thử thủ công cần làm khi demo (nhóm điền)

| ID | Kịch bản | Kết quả | Ghi chú |
|---|---|---|---|
| AI-M01 | 5 người × 10 lần, nhận đúng ≥ 95% | | |
| AI-M02 | 3 người lạ × 10 lần, nhận nhầm = 0 | | |
| AI-M03 | Đeo khẩu trang | | |
| AI-M04 | Ảnh in / ảnh trên điện thoại | | |
| AI-M05 | Thời gian phản hồi /api/recognize | | |
| FW-M01..M04 | Nạp và chạy ESP32-CAM | | |
| IOT-M01 | Dashboard ThingsBoard nhận sự kiện | | |
| DT-M01..M08 | Desktop | | |
| AP-M01..M06 | App | | |
| WB-M01..M05 | Web | | |
| SIM-M01..M07 | Bo mạch ảo + Wokwi | | |
