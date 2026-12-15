/*
 * FaceAttend-IoT - Mô phỏng mạch trên Wokwi (https://wokwi.com)
 *
 * Cùng sơ đồ chân với FaceAttendCam.ino (PIR=13, nút=14, LED xanh=15, LED đỏ=2, còi=12, flash=4)
 * nhưng chạy trên board ESP32 DevKit vì Wokwi chưa có linh kiện camera OV2640.
 *
 * Wokwi bản miễn phí không gọi được server trên máy bạn (localhost), nên thiết bị ảo
 * nói chuyện qua MQTT broker công cộng; scripts/wokwi_bridge.py trên máy bạn chuyển tiếp
 * sang server FaceAttend:
 *
 *   [Wokwi ESP32] --MQTT--> broker.hivemq.com --MQTT--> [wokwi_bridge.py] --HTTP--> [server :8000]
 *        ^------------------- kết quả (led, status, mã NV) -----------------------------'
 *
 * Công tắc gạt (GPIO27) chọn nguồn ảnh:
 *   - Trái  : "webcam máy tính" -> chỉ gửi tín hiệu kích hoạt + header; bridge chụp webcam
 *             thật trên máy bạn (ảnh khuôn mặt KHÔNG đi qua Internet).
 *   - Phải  : "ảnh mẫu"        -> gửi ảnh JPEG mẫu nhúng sẵn trong firmware (kiểm thử đường truyền).
 */
#include <WiFi.h>
#include <PubSubClient.h>
#include "sample_jpeg.h"
#include "att_codec.h"

// ======= ĐỔI TOPIC_ID cho riêng nhóm bạn (giống tham số --topic của bridge) =======
const char *TOPIC_ID = "faceattend-do81edp";
const char *MQTT_HOST = "broker.hivemq.com";
const uint16_t DEVICE_ID = 2;

#define PIN_PIR 13
#define PIN_BUTTON 14
#define PIN_LED_OK 15
#define PIN_LED_FAIL 2
#define PIN_BUZZER 12
#define PIN_FLASH 4
#define PIN_SOURCE 27  // công tắc gạt: LOW = webcam qua bridge, HIGH = ảnh mẫu

const uint32_t MIN_INTERVAL_MS = 2500;
const uint32_t RESULT_TIMEOUT_MS = 8000;

WiFiClient net;
PubSubClient mqtt(net);
String tTrigger, tFrame, tResult, tStatus;
uint32_t lastShot = 0, sent = 0, failed = 0;
volatile bool waiting = false;
uint32_t waitSince = 0;
String lastLed = "", lastStatus = "", lastCode = "";

void beep(int ms) { tone(PIN_BUZZER, 2700, ms); delay(ms); noTone(PIN_BUZZER); }

void signalResult(const String &led) {
  if (led == "green") { digitalWrite(PIN_LED_OK, HIGH); beep(120); }
  else if (led == "yellow") { digitalWrite(PIN_LED_OK, HIGH); digitalWrite(PIN_LED_FAIL, HIGH); delay(150); }
  else { digitalWrite(PIN_LED_FAIL, HIGH); beep(60); delay(80); beep(60); }
  delay(600);
  digitalWrite(PIN_LED_OK, LOW);
  digitalWrite(PIN_LED_FAIL, LOW);
}

String jsonField(const String &body, const char *key) {
  String k = String("\"") + key + "\":";
  int i = body.indexOf(k);
  if (i < 0) return "";
  i += k.length();
  while (i < (int)body.length() && body[i] == ' ') i++;
  if (body[i] == '"') return body.substring(i + 1, body.indexOf('"', i + 1));
  int j = i;
  while (j < (int)body.length() && body[j] != ',' && body[j] != '}') j++;
  return body.substring(i, j);
}

void onMessage(char *topic, byte *payload, unsigned int len) {
  String body;
  for (unsigned int i = 0; i < len; i++) body += (char)payload[i];
  if (String(topic) != tResult) return;
  lastLed = jsonField(body, "led");
  lastStatus = jsonField(body, "status");
  lastCode = jsonField(body, "code");
  Serial.printf("[KẾT QUẢ] %s\n", body.c_str());
  if (lastLed.length() && lastLed != "red") sent++; else failed++;
  waiting = false;
  signalResult(lastLed);
}

void connectWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  Serial.print("WiFi Wokwi-GUEST");
  WiFi.begin("Wokwi-GUEST", "", 6);
  while (WiFi.status() != WL_CONNECTED) { delay(250); Serial.print("."); }
  Serial.printf(" OK IP=%s\n", WiFi.localIP().toString().c_str());
}

void connectMqtt() {
  while (!mqtt.connected()) {
    String cid = String("fa-wokwi-") + String((uint32_t)ESP.getEfuseMac(), HEX);
    Serial.printf("MQTT %s ... ", MQTT_HOST);
    if (mqtt.connect(cid.c_str())) {
      Serial.println("OK");
      mqtt.subscribe(tResult.c_str(), 1);
      mqtt.publish(tStatus.c_str(), "{\"online\":true}", true);
    } else {
      Serial.printf("lỗi %d, thử lại\n", mqtt.state());
      delay(1500);
    }
  }
}

bool sendShot(uint8_t flags) {
  bool useSample = digitalRead(PIN_SOURCE) == HIGH;
  uint8_t hdr[ATT_HEADER_SIZE];
  uint32_t ts = millis() / 1000;  // Wokwi không có NTP thật -> dùng giây từ lúc chạy
  if (useSample) {
    // gói nhị phân: 16 byte header + JPEG
    att_pack_header(hdr, DEVICE_ID, ts, SAMPLE_JPEG_LEN, flags);
    static uint8_t buf[ATT_HEADER_SIZE + 4096];
    memcpy(buf, hdr, ATT_HEADER_SIZE);
    memcpy_P(buf + ATT_HEADER_SIZE, SAMPLE_JPEG, SAMPLE_JPEG_LEN);
    Serial.printf("Gửi ảnh mẫu %u byte + header\n", (unsigned)SAMPLE_JPEG_LEN);
    return mqtt.publish(tFrame.c_str(), buf, ATT_HEADER_SIZE + SAMPLE_JPEG_LEN);
  }
  // chỉ gửi tín hiệu kích hoạt: payload_len = 0, bridge chụp webcam và đóng gói lại
  att_pack_header(hdr, DEVICE_ID, ts, 0, flags);
  char hex[ATT_HEADER_SIZE * 2 + 1];
  for (int i = 0; i < ATT_HEADER_SIZE; i++) sprintf(hex + i * 2, "%02x", hdr[i]);
  char msg[96];
  snprintf(msg, sizeof(msg), "{\"packet\":\"%s\",\"source\":\"webcam\"}", hex);
  Serial.printf("Gửi tín hiệu kích hoạt, header=%s\n", hex);
  return mqtt.publish(tTrigger.c_str(), msg);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_PIR, INPUT);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_SOURCE, INPUT);
  pinMode(PIN_LED_OK, OUTPUT);
  pinMode(PIN_LED_FAIL, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_FLASH, OUTPUT);
  String base = String("faceattend/") + TOPIC_ID;
  tTrigger = base + "/trigger"; tFrame = base + "/frame";
  tResult = base + "/result";   tStatus = base + "/status";

  Serial.println("FaceAttend-IoT (Wokwi) khởi động");
  connectWifi();
  mqtt.setServer(MQTT_HOST, 1883);
  mqtt.setBufferSize(ATT_HEADER_SIZE + 4096 + 128);
  mqtt.setCallback(onMessage);
  connectMqtt();
  Serial.printf("Topic: %s/*  -- chạy wokwi_bridge.py --topic %s trên máy có server\n", base.c_str(), TOPIC_ID);
  beep(50);
}

void loop() {
  connectWifi();
  connectMqtt();
  mqtt.loop();

  if (waiting && millis() - waitSince > RESULT_TIMEOUT_MS) {
    Serial.println("Hết thời gian chờ kết quả (bridge/server chưa chạy?)");
    waiting = false;
    failed++;
    signalResult("red");
  }

  bool pir = digitalRead(PIN_PIR) == HIGH;
  bool btn = digitalRead(PIN_BUTTON) == LOW;
  if ((pir || btn) && !waiting && millis() - lastShot > MIN_INTERVAL_MS) {
    lastShot = millis();
    Serial.printf("[%s] kích hoạt\n", pir ? "PIR GPIO13" : "NÚT GPIO14");
    digitalWrite(PIN_FLASH, HIGH);
    if (sendShot(0x01)) { waiting = true; waitSince = millis(); }
    else { Serial.println("MQTT publish lỗi"); failed++; signalResult("red"); }
    digitalWrite(PIN_FLASH, LOW);
  }
  delay(20);
}
