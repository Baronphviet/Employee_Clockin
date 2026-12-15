/*
 * FaceAttendCam.ino - Firmware thiết bị chấm công ESP32-CAM (AI-Thinker)
 *
 * Phát triển từ ví dụ mã nguồn mở CameraWebServer của espressif/arduino-esp32
 * (LGPL-2.1, bản gốc lưu ở third_party/upstream_CameraWebServer).
 * Giữ lại: cấu hình camera, bảng chân camera_pins.h, quy tắc PSRAM.
 * Phát triển thêm:
 *   - Kích hoạt chụp bằng cảm biến PIR (GPIO13) hoặc nút nhấn (GPIO14), có chống dội
 *   - Đồng bộ giờ NTP (múi giờ +7) để gắn timestamp
 *   - Đóng gói header 16 byte bằng module att_codec (CRC-16) -> gửi HTTP POST ảnh JPEG
 *   - Đọc phản hồi JSON của server, báo bằng LED xanh/đỏ + còi
 *   - Hàng đợi gửi lại (retry) khi mất WiFi, watchdog tự khởi động lại
 *   - Endpoint /status, /capture giữ tương thích bản gốc để debug
 */
#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <WebServer.h>
#include <time.h>
#include "esp_camera.h"
#include "esp_task_wdt.h"

#define CAMERA_MODEL_AI_THINKER
#include "camera_pins.h"
extern "C" {
#include "att_codec.h"
}

// ================== CẤU HÌNH (sửa cho phù hợp) ==================
const char *WIFI_SSID = "TEN_WIFI";
const char *WIFI_PASS = "MAT_KHAU_WIFI";
const char *SERVER_URL = "http://192.168.1.10:8000/api/devices/esp32cam-01/frame";
const char *DEVICE_KEY = "esp32-demo-key";
const uint16_t DEVICE_ID = 1;

#define PIN_PIR 13          // cảm biến chuyển động HC-SR501 (OUT)
#define PIN_BUTTON 14       // nút nhấn chấm công (kéo lên nội)
#define PIN_LED_OK 15       // LED xanh
#define PIN_LED_FAIL 2      // LED đỏ
#define PIN_BUZZER 12       // còi (qua transistor)
#define PIN_FLASH 4         // đèn flash trên bo

const uint32_t MIN_INTERVAL_MS = 2500;  // tối thiểu giữa 2 lần gửi
const int MAX_RETRY = 3;
// ================================================================

WebServer web(80);
uint32_t lastShot = 0, framesSent = 0, framesFailed = 0;
String lastResult = "-";

static void beep(int ms) {
  digitalWrite(PIN_BUZZER, HIGH);
  delay(ms);
  digitalWrite(PIN_BUZZER, LOW);
}

static void signalResult(const String &led) {
  if (led == "green") {
    digitalWrite(PIN_LED_OK, HIGH); beep(120);
  } else if (led == "yellow") {
    digitalWrite(PIN_LED_OK, HIGH); digitalWrite(PIN_LED_FAIL, HIGH); delay(150);
  } else {
    digitalWrite(PIN_LED_FAIL, HIGH); beep(60); delay(80); beep(60);
  }
  delay(600);
  digitalWrite(PIN_LED_OK, LOW);
  digitalWrite(PIN_LED_FAIL, LOW);
}

static bool initCamera() {
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;
  c.ledc_timer = LEDC_TIMER_0;
  c.pin_d0 = Y2_GPIO_NUM; c.pin_d1 = Y3_GPIO_NUM; c.pin_d2 = Y4_GPIO_NUM; c.pin_d3 = Y5_GPIO_NUM;
  c.pin_d4 = Y6_GPIO_NUM; c.pin_d5 = Y7_GPIO_NUM; c.pin_d6 = Y8_GPIO_NUM; c.pin_d7 = Y9_GPIO_NUM;
  c.pin_xclk = XCLK_GPIO_NUM; c.pin_pclk = PCLK_GPIO_NUM; c.pin_vsync = VSYNC_GPIO_NUM;
  c.pin_href = HREF_GPIO_NUM; c.pin_sccb_sda = SIOD_GPIO_NUM; c.pin_sccb_scl = SIOC_GPIO_NUM;
  c.pin_pwdn = PWDN_GPIO_NUM; c.pin_reset = RESET_GPIO_NUM;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  // VGA 640x480 đủ cho YuNet/SFace, ảnh ~25-40KB -> gửi nhanh qua WiFi
  c.frame_size = FRAMESIZE_VGA;
  c.jpeg_quality = 12;
  c.fb_count = psramFound() ? 2 : 1;
  c.fb_location = psramFound() ? CAMERA_FB_IN_PSRAM : CAMERA_FB_IN_DRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;
  if (esp_camera_init(&c) != ESP_OK) return false;
  sensor_t *s = esp_camera_sensor_get();
  s->set_brightness(s, 1);
  s->set_whitebal(s, 1);
  return true;
}

static void connectWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  WiFi.setSleep(false);
  uint32_t t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) {
    delay(300);
    esp_task_wdt_reset();
  }
  Serial.printf("WiFi: %s IP=%s\n", WiFi.status() == WL_CONNECTED ? "OK" : "FAIL",
                WiFi.localIP().toString().c_str());
}

static String extractJson(const String &body, const char *key) {
  // Trích giá trị chuỗi đơn giản "key":"value" (tránh thêm thư viện JSON)
  String k = String("\"") + key + "\":";
  int i = body.indexOf(k);
  if (i < 0) return "";
  i += k.length();
  while (i < (int)body.length() && body[i] == ' ') i++;
  if (body[i] == '"') {
    int j = body.indexOf('"', i + 1);
    return body.substring(i + 1, j);
  }
  int j = i;
  while (j < (int)body.length() && body[j] != ',' && body[j] != '}') j++;
  return body.substring(i, j);
}

static bool sendFrame(uint8_t flags) {
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) { Serial.println("Chụp ảnh lỗi"); return false; }

  uint8_t hdr[ATT_HEADER_SIZE];
  att_pack_header(hdr, DEVICE_ID, (uint32_t)time(nullptr), fb->len, flags);
  char hex[ATT_HEADER_SIZE * 2 + 1];
  for (int i = 0; i < ATT_HEADER_SIZE; i++) sprintf(hex + i * 2, "%02x", hdr[i]);

  bool ok = false;
  for (int attempt = 0; attempt < MAX_RETRY && !ok; attempt++) {
    connectWifi();
    if (attempt > 0) {  // đánh dấu gói gửi lại rồi đóng gói lại header
      att_pack_header(hdr, DEVICE_ID, (uint32_t)time(nullptr), fb->len, flags | 0x04);
      for (int i = 0; i < ATT_HEADER_SIZE; i++) sprintf(hex + i * 2, "%02x", hdr[i]);
    }
    HTTPClient http;
    http.begin(SERVER_URL);
    http.setTimeout(8000);
    http.addHeader("Content-Type", "image/jpeg");
    http.addHeader("X-Api-Key", DEVICE_KEY);
    http.addHeader("X-FA-Packet", hex);
    int code = http.POST(fb->buf, fb->len);
    if (code == 200) {
      String body = http.getString();
      String led = extractJson(body, "led");
      lastResult = extractJson(body, "name") + " " + extractJson(body, "status");
      Serial.printf("[%d] %s\n", code, body.c_str());
      signalResult(led);
      ok = true;
    } else {
      Serial.printf("HTTP lỗi %d (lần %d)\n", code, attempt + 1);
      if (code >= 400 && code < 500) { http.end(); break; }  // sai key / gói hỏng: gửi lại vô ích
      delay(500 * (attempt + 1));
    }
    http.end();
  }
  esp_camera_fb_return(fb);
  ok ? framesSent++ : framesFailed++;
  if (!ok) signalResult("red");
  return ok;
}

static void handleStatus() {
  char buf[256];
  snprintf(buf, sizeof(buf),
           "{\"device_id\":%u,\"ip\":\"%s\",\"rssi\":%d,\"sent\":%lu,\"failed\":%lu,\"heap\":%u,\"last\":\"%s\"}",
           DEVICE_ID, WiFi.localIP().toString().c_str(), WiFi.RSSI(), (unsigned long)framesSent,
           (unsigned long)framesFailed, ESP.getFreeHeap(), lastResult.c_str());
  web.send(200, "application/json", buf);
}

static void handleCapture() {  // giống /capture của CameraWebServer gốc
  camera_fb_t *fb = esp_camera_fb_get();
  if (!fb) { web.send(500, "text/plain", "capture failed"); return; }
  web.sendHeader("Content-Disposition", "inline; filename=capture.jpg");
  web.send_P(200, "image/jpeg", (const char *)fb->buf, fb->len);
  esp_camera_fb_return(fb);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_PIR, INPUT);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_LED_OK, OUTPUT);
  pinMode(PIN_LED_FAIL, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_FLASH, OUTPUT);

  if (!initCamera()) {
    Serial.println("Khởi tạo camera thất bại -> khởi động lại");
    delay(2000);
    ESP.restart();
  }
  esp_task_wdt_config_t wdt = {.timeout_ms = 30000, .idle_core_mask = 0, .trigger_panic = true};
  if (esp_task_wdt_reconfigure(&wdt) != ESP_OK) esp_task_wdt_init(&wdt);
  esp_task_wdt_add(NULL);

  connectWifi();
  configTime(7 * 3600, 0, "pool.ntp.org", "time.google.com");
  web.on("/status", handleStatus);
  web.on("/capture", handleCapture);
  web.begin();
  Serial.println("FaceAttendCam sẵn sàng");
  beep(50);
}

void loop() {
  esp_task_wdt_reset();
  web.handleClient();
  bool trigger = digitalRead(PIN_PIR) == HIGH || digitalRead(PIN_BUTTON) == LOW;
  if (trigger && millis() - lastShot > MIN_INTERVAL_MS) {
    lastShot = millis();
    uint8_t flags = 0x01;  // bit0: kích hoạt bởi chuyển động/nút
    sensor_t *s = esp_camera_sensor_get();
    if (s && s->status.aec_value > 1000) {  // trời tối -> bật flash
      flags |= 0x02;
      digitalWrite(PIN_FLASH, HIGH);
      delay(80);
    }
    sendFrame(flags);
    digitalWrite(PIN_FLASH, LOW);
  }
  delay(20);
}
