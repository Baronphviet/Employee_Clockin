/*
 * FaceAttend-IoT – MẠCH TỔNG THỂ ALL-IN-ONE (Màn hình màu TFT ILI9341 320x240)
 *
 * Phần cứng trên 1 mạch ESP32 DevKit:
 *   1. Màn hình màu TFT ILI9341 320x240 (SPI chung 18/19/23, CS=21, DC=22):
 *      - Giao diện Biometric Terminal nhiều màu, hiển thị trạng thái cửa,
 *        kết quả nhận diện AI / Anti-Spoofing / RFID và bộ đếm lượt chấm công.
 *   2. Cụm Camera AI + Anti-Spoofing (qua cầu nối wokwi_bridge.py dùng webcam máy tính):
 *      - Cảm biến chuyển động PIR (GPIO35) hoặc phím 'C' -> nháy LED Flash (GPIO12)
 *      - Đóng gói header nhị phân 16 byte chuẩn att_codec -> MQTT faceattend/<TOPIC>/trigger
 *   3. Cụm Kiểm soát ra vào & Báo động:
 *      - Đầu đọc thẻ RFID MFRC522 (SPI CS=5, RST=4) + Bàn phím 4x4 (PIN)
 *      - Relay khoá cửa (GPIO16) + Công tắc cửa từ (GPIO34) + LED báo động (GPIO2) + Còi (GPIO17)
 */
#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <SPI.h>
#include <MFRC522.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ILI9341.h>
#include <Keypad.h>

// ======= TOPIC_ID khớp tham số --topic của scripts/wokwi_bridge.py =======
const char *TOPIC_ID = "faceattend-do81edp";
const char *MQTT_HOST = "broker.hivemq.com";
const char *STATIONS[] = {"station-01", "station-02"};
const uint16_t CAM_DEVICE_ID = 2;

// ---- sơ đồ chân ----
#define PIN_RC522_SS 5
#define PIN_RC522_RST 4
#define PIN_SCK 18
#define PIN_MISO 19
#define PIN_MOSI 23
#define PIN_TFT_CS 21
#define PIN_TFT_DC 22
#define PIN_RELAY 16
#define PIN_BUZZER 17
#define PIN_DOOR 34
#define PIN_PIR 35
#define PIN_FLASH 12
#define PIN_ALARM_LED 2
#define PIN_ROW1 13
#define PIN_ROW2 14
#define PIN_ROW3 27
#define PIN_ROW4 26
#define PIN_COL1 25
#define PIN_COL2 33
#define PIN_COL3 32
#define PIN_COL4 15

// ---- Bảng màu RGB565 chuẩn Biometric Terminal ----
#define C_BG      0x0884  // #0B1120
#define C_CARD    0x10C5  // #111827
#define C_BORDER  0x320A  // #334155
#define C_HEADER  0x0BB5  // #0F766E (Teal)
#define C_OK      0x04AD  // #059669 (Green)
#define C_ERR     0xD924  // #DC2626 (Red)
#define C_INFO    0x231D  // #2563EB (Blue)
#define C_WARN    0xDBA0  // #D97706 (Amber)
#define C_TEXT    0xFFFF
#define C_MUTED   0x9537

const uint32_t REPLY_TIMEOUT_MS = 12000;
const uint32_t PIN_TIMEOUT_MS = 20000;
const uint32_t SAME_CARD_MS = 3000;
const uint32_t PIR_COOLDOWN_MS = 5000;

MFRC522 rfid(PIN_RC522_SS, PIN_RC522_RST);
Adafruit_ILI9341 tft(PIN_TFT_CS, PIN_TFT_DC, -1);
char keys[4][4] = {{'1', '2', '3', 'A'}, {'4', '5', '6', 'B'}, {'7', '8', '9', 'C'}, {'*', '0', '#', 'D'}};
byte rowPins[4] = {PIN_ROW1, PIN_ROW2, PIN_ROW3, PIN_ROW4};
byte colPins[4] = {PIN_COL1, PIN_COL2, PIN_COL3, PIN_COL4};
Keypad keypad = Keypad(makeKeymap(keys), rowPins, colPins, 4, 4);

WiFiClient net;
PubSubClient mqtt(net);

enum StationState { ST_IDLE, ST_WAIT_REPLY, ST_WAIT_FACE_CAM, ST_ENTER_PIN, ST_SHOW };
StationState state = ST_IDLE;
int stationIdx = 0;
String pendingUid = "", pin = "", lastUid = "";
uint32_t stateSince = 0, lastCardAt = 0, lastPirAt = 0, unlockUntil = 0, showUntil = 0;
uint32_t okCount = 0, errCount = 0;
bool doorOpen = false, alarmOn = false, lastPir = false;

String base() { return String("faceattend/") + TOPIC_ID + "/station/" + STATIONS[stationIdx]; }
String camTriggerTopic() { return String("faceattend/") + TOPIC_ID + "/trigger"; }
String camResultTopic() { return String("faceattend/") + TOPIC_ID + "/result"; }

// ------------------------------------------------------------------ att_codec (16-byte header)
uint16_t attCrc16(const uint8_t *data, size_t len) {
  uint16_t crc = 0xFFFF;
  for (size_t i = 0; i < len; i++) {
    crc ^= (uint16_t)data[i] << 8;
    for (int b = 0; b < 8; b++) crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x1021) : (uint16_t)(crc << 1);
  }
  return crc;
}

String packCameraHeaderHex(uint8_t flags) {
  uint8_t h[16];
  uint32_t ts = millis() / 1000;
  h[0] = 0x46; h[1] = 0x41; h[2] = 0x01; h[3] = flags;
  h[4] = (uint8_t)(CAM_DEVICE_ID & 0xFF); h[5] = (uint8_t)(CAM_DEVICE_ID >> 8);
  h[6] = (uint8_t)(ts & 0xFF); h[7] = (uint8_t)((ts >> 8) & 0xFF);
  h[8] = (uint8_t)((ts >> 16) & 0xFF); h[9] = (uint8_t)((ts >> 24) & 0xFF);
  h[10] = 0; h[11] = 0; h[12] = 0; h[13] = 0;
  uint16_t crc = attCrc16(h, 14);
  h[14] = (uint8_t)(crc & 0xFF); h[15] = (uint8_t)(crc >> 8);
  String out = "";
  for (int i = 0; i < 16; i++) { if (h[i] < 0x10) out += '0'; out += String(h[i], HEX); }
  return out;
}

// ------------------------------------------------------------------ Giao diện đồ hoạ TFT ILI9341 (320x240)
void drawHeader() {
  tft.fillRect(0, 0, 320, 34, C_HEADER);
  tft.setTextSize(2);
  tft.setTextColor(C_TEXT);
  tft.setCursor(10, 9);
  tft.print("FACEATTEND");

  tft.setTextSize(1);
  tft.setCursor(142, 13);
  tft.print(STATIONS[stationIdx]);

  bool online = WiFi.isConnected() && mqtt.connected();
  tft.fillCircle(248, 17, 5, online ? 0x07E0 : C_WARN);
  tft.setCursor(258, 13);
  tft.print(online ? "MQTT:ON" : "NO MQTT");
}

void drawStatsBar() {
  // 3 ô trạng thái phía dưới (y = 166..210)
  tft.fillRoundRect(10, 166, 94, 44, 6, C_CARD);
  tft.drawRoundRect(10, 166, 94, 44, 6, C_BORDER);
  tft.setTextSize(1); tft.setTextColor(C_MUTED); tft.setCursor(18, 173); tft.print("HOP LE");
  tft.setTextSize(2); tft.setTextColor(C_OK); tft.setCursor(18, 188); tft.print(okCount);

  tft.fillRoundRect(113, 166, 94, 44, 6, C_CARD);
  tft.drawRoundRect(113, 166, 94, 44, 6, C_BORDER);
  tft.setTextSize(1); tft.setTextColor(C_MUTED); tft.setCursor(121, 173); tft.print("TU CHOI");
  tft.setTextSize(2); tft.setTextColor(C_ERR); tft.setCursor(121, 188); tft.print(errCount);

  tft.fillRoundRect(216, 166, 94, 44, 6, C_CARD);
  tft.drawRoundRect(216, 166, 94, 44, 6, C_BORDER);
  tft.setTextSize(1); tft.setTextColor(C_MUTED); tft.setCursor(224, 173); tft.print("CUA");
  tft.setTextSize(2);
  if (alarmOn) { tft.setTextColor(C_ERR); tft.setCursor(224, 188); tft.print("BAO!"); }
  else if (unlockUntil) { tft.setTextColor(C_OK); tft.setCursor(224, 188); tft.print("MO"); }
  else { tft.setTextColor(C_TEXT); tft.setCursor(224, 188); tft.print("DONG"); }

  // Thanh phím tắt đáy màn hình
  tft.fillRect(0, 218, 320, 22, C_CARD);
  tft.setTextSize(1); tft.setTextColor(C_MUTED);
  tft.setCursor(12, 225);
  tft.print("[A] Doi tram    [C] Camera AI    [D] Thong tin");
}

void drawScreen(uint16_t accent, const String &title, const String &l1, const String &l2, const String &l3) {
  drawHeader();
  tft.fillRect(0, 34, 320, 130, C_BG);
  tft.fillRoundRect(10, 44, 300, 114, 8, C_CARD);
  tft.drawRoundRect(10, 44, 300, 114, 8, accent);
  tft.fillRect(10, 44, 8, 114, accent);

  tft.setTextSize(2);
  tft.setTextColor(accent);
  tft.setCursor(28, 56);
  tft.print(title.substring(0, 22));

  tft.setTextSize(2);
  tft.setTextColor(C_TEXT);
  tft.setCursor(28, 86);
  tft.print(l1.substring(0, 22));

  tft.setTextSize(1);
  tft.setTextColor(C_MUTED);
  tft.setCursor(28, 116);
  tft.print(l2.substring(0, 42));
  tft.setCursor(28, 134);
  tft.print(l3.substring(0, 42));

  drawStatsBar();
}

void idleScreen() {
  if (alarmOn) {
    drawScreen(C_ERR, "CANH BAO BAO DONG", "CUA MO TRAI PHEP!", "Quet the hop le de tat", "Khu vuc: " + String(STATIONS[stationIdx]));
  } else {
    drawScreen(C_INFO, "SAN SANG CHAM CONG", "Quet the RFID / Bam C",
               stationIdx == 0 ? "Cua chinh: cham cong tu dong" : "Phong server: RFID + PIN + Mat",
               "Hoac kich hoat cam bien PIR");
  }
}

void pinScreen() {
  String stars = "";
  for (unsigned i = 0; i < pin.length(); i++) stars += '*';
  drawScreen(C_WARN, "NHAP MA PIN", "PIN: " + (stars.length() ? stars : String("____")),
             "The: " + pendingUid, "Bam # de gui  |  * de huy");
}

// ------------------------------------------------------------------ âm thanh / khoá
void beep(int ms, int freq = 2700) { tone(PIN_BUZZER, freq, ms); delay(ms + 30); noTone(PIN_BUZZER); }

void unlock(uint32_t ms) {
  digitalWrite(PIN_RELAY, HIGH);
  unlockUntil = millis() + ms;
  beep(120);
}

// ------------------------------------------------------------------ Camera AI trigger
void triggerFaceScan(bool fromPir) {
  if (!mqtt.connected()) return;
  digitalWrite(PIN_FLASH, HIGH);
  String pkt = packCameraHeaderHex(fromPir ? 0x01 : 0x00);
  String payload = "{\"packet\":\"" + pkt + "\",\"source\":\"webcam\"}";
  mqtt.publish(camTriggerTopic().c_str(), payload.c_str());
  delay(150);
  digitalWrite(PIN_FLASH, LOW);
  state = ST_WAIT_FACE_CAM;
  stateSince = millis();
  drawScreen(C_INFO, "CAMERA AI + LIVENESS", "Dang chup & nhan dien...",
             fromPir ? "Nguon: Cam bien PIR" : "Nguon: Bam phim C",
             "Vui long nhin thang vao camera");
  Serial.println("[CAM] Trigger sent: " + pkt);
}

// ------------------------------------------------------------------ MQTT Station & Camera
void publishScan(const String &uid, const String &p) {
  JsonDocument d;
  d["uid"] = uid;
  if (p.length()) d["pin"] = p;
  String out;
  serializeJson(d, out);
  mqtt.publish((base() + "/scan").c_str(), out.c_str());
  state = ST_WAIT_REPLY;
  stateSince = millis();
  drawScreen(C_WARN, "DANG XAC THUC...", "The: " + uid,
             p.length() ? "Da gui kem ma PIN" : "Dang kiem tra quyen ra vao",
             "Cho phan hoi tu may chu...");
}

void publishDoor(bool open) {
  String out = String("{\"open\":") + (open ? 1 : 0) + "}";
  mqtt.publish((base() + "/door").c_str(), out.c_str());
}

void onMessage(char *topic, byte *payload, unsigned int len) {
  String t = String(topic);
  JsonDocument d;
  if (deserializeJson(d, payload, len)) return;

  if (t == camResultTopic()) {
    if (state != ST_WAIT_FACE_CAM) return;
    String led = d["led"] | "red";
    String status = d["status"] | "error";
    String code = d["code"] | "";
    Serial.printf("[CAM reply] led=%s status=%s code=%s\n", led.c_str(), status.c_str(), code.c_str());
    if (led == "green") {
      okCount++;
      alarmOn = false;
      digitalWrite(PIN_ALARM_LED, LOW);
      unlock(5000);
      drawScreen(C_OK, "MO CUA (FACE AI)", code.length() ? code : status, "Trang thai: " + status, "Chong gia mao: DAT (Mo 5s)");
    } else if (status == "spoof_suspected" || status == "liveness_failed") {
      errCount++;
      digitalWrite(PIN_ALARM_LED, HIGH);
      drawScreen(C_ERR, "CANH BAO GIA MAO!", "TU CHOI CHAM CONG", "Ly do: " + status, "Phat hien anh / gia lap");
      beep(200, 900); delay(60); beep(200, 900);
      digitalWrite(PIN_ALARM_LED, alarmOn ? HIGH : LOW);
    } else {
      errCount++;
      drawScreen(led == "yellow" ? C_WARN : C_ERR,
                 led == "yellow" ? "CHUA THAY MAT" : "KHONG NHAN RA",
                 "Trang thai: " + status, "Dua mat vao giua khung", "Thu lai sau vai giay");
      beep(90, 1000);
    }
    state = ST_SHOW;
    showUntil = millis() + 4500;
    return;
  }

  if (t != base() + "/reply") return;
  String decision = d["decision"] | "ERROR";
  String lines[4];
  int n = 0;
  for (JsonVariant v : d["lines"].as<JsonArray>()) if (n < 4) lines[n++] = v.as<String>();
  Serial.printf("[reply] %s\n", decision.c_str());

  if (decision == "ALARM") {
    alarmOn = true;
    errCount++;
    digitalWrite(PIN_ALARM_LED, HIGH);
    drawScreen(C_ERR, "CANH BAO CAY CUA!", n > 0 ? lines[0] : "MO CUA TRAI PHEP",
               n > 1 ? lines[1] : "Su kien da ghi ve Server", "Quet the hop le de tat bao dong");
    for (int i = 0; i < 4; i++) beep(150, 1800);
    showUntil = millis() + 4500;
    state = ST_SHOW;
    return;
  }
  if (state != ST_WAIT_REPLY) return;
  if (decision == "NEED_PIN") {
    pin = "";
    state = ST_ENTER_PIN;
    stateSince = millis();
    beep(60);
    pinScreen();
    return;
  }
  if (decision == "GRANTED") {
    okCount++;
    alarmOn = false;
    digitalWrite(PIN_ALARM_LED, LOW);
    unlock(d["unlock_ms"] | 5000);
    drawScreen(C_OK, "MO CUA (RFID)", n > 0 ? lines[0] : pendingUid, n > 1 ? lines[1] : "Xac thuc hop le", "Relay da mo khoa");
  } else {
    errCount++;
    drawScreen(C_ERR, decision == "DENIED" ? "TU CHOI TRUY CAP" : decision,
               n > 0 ? lines[0] : pendingUid, n > 1 ? lines[1] : "Khong du quyen / sai PIN", "");
    digitalWrite(PIN_ALARM_LED, HIGH);
    beep(80, 900); delay(60); beep(80, 900); delay(60); beep(80, 900);
    digitalWrite(PIN_ALARM_LED, alarmOn ? HIGH : LOW);
  }
  state = ST_SHOW;
  showUntil = millis() + 4500;
}

void ensureMqtt() {
  if (mqtt.connected()) return;
  static uint32_t lastTry = 0;
  if (millis() - lastTry < 3000) return;
  lastTry = millis();
  String id = String("fa-tft-") + String((uint32_t)ESP.getEfuseMac(), HEX);
  if (mqtt.connect(id.c_str())) {
    mqtt.subscribe((String("faceattend/") + TOPIC_ID + "/station/+/reply").c_str());
    mqtt.subscribe(camResultTopic().c_str());
    mqtt.publish((String("faceattend/") + TOPIC_ID + "/status").c_str(), "{\"online\":true}", true);
    Serial.println("MQTT OK, topic " + base() + " & " + camTriggerTopic());
    if (state == ST_IDLE) idleScreen();
  }
}

// ------------------------------------------------------------------ RFID
String readUid() {
  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial()) return "";
  String s = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    if (i) s += ':';
    if (rfid.uid.uidByte[i] < 0x10) s += '0';
    s += String(rfid.uid.uidByte[i], HEX);
  }
  s.toUpperCase();
  rfid.PICC_HaltA();
  return s;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_RC522_SS, OUTPUT); digitalWrite(PIN_RC522_SS, HIGH);
  pinMode(PIN_TFT_CS, OUTPUT); digitalWrite(PIN_TFT_CS, HIGH);
  pinMode(PIN_RELAY, OUTPUT);
  pinMode(PIN_ALARM_LED, OUTPUT);
  pinMode(PIN_FLASH, OUTPUT);
  pinMode(PIN_DOOR, INPUT);
  pinMode(PIN_PIR, INPUT);

  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI);
  tft.begin();
  tft.setRotation(1);
  tft.fillScreen(C_BG);
  rfid.PCD_Init();

  drawScreen(C_INFO, "KHOI DONG HE THONG", "FaceAttend-IoT v2", "Dang ket noi WiFi Wokwi-GUEST...", "Khoi tao RFID & Camera AI");

  WiFi.begin("Wokwi-GUEST", "", 6);
  while (WiFi.status() != WL_CONNECTED) delay(100);
  Serial.println("WiFi OK " + WiFi.localIP().toString());

  mqtt.setServer(MQTT_HOST, 1883);
  mqtt.setBufferSize(768);
  mqtt.setCallback(onMessage);
  doorOpen = digitalRead(PIN_DOOR);
  lastPir = digitalRead(PIN_PIR);
  idleScreen();
}

void loop() {
  ensureMqtt();
  mqtt.loop();
  uint32_t now = millis();

  if (unlockUntil && now > unlockUntil) {
    digitalWrite(PIN_RELAY, LOW);
    unlockUntil = 0;
    if (state == ST_IDLE) idleScreen();
  }

  bool d = digitalRead(PIN_DOOR);
  if (d != doorOpen) {
    doorOpen = d;
    publishDoor(d);
    Serial.printf("Cua %s\n", d ? "MO" : "DONG");
  }

  bool pir = digitalRead(PIN_PIR);
  if (pir && !lastPir && state == ST_IDLE && mqtt.connected() && (now - lastPirAt > PIR_COOLDOWN_MS)) {
    lastPirAt = now;
    triggerFaceScan(true);
  }
  lastPir = pir;

  char k = keypad.getKey();
  if (k == 'A' && (state == ST_IDLE || state == ST_SHOW)) {
    stationIdx = 1 - stationIdx;
    beep(40);
    state = ST_IDLE;
    idleScreen();
  } else if (k == 'C' && state == ST_IDLE && mqtt.connected()) {
    beep(40);
    triggerFaceScan(false);
  } else if (k == 'D' && state == ST_IDLE) {
    drawScreen(C_INFO, "THONG TIN KET NOI", "IP: " + WiFi.localIP().toString(),
               String("Topic: ") + TOPIC_ID,
               String("MQTT: ") + (mqtt.connected() ? "Connected" : "Offline"));
    state = ST_SHOW; showUntil = now + 5000;
  } else if (state == ST_ENTER_PIN && k) {
    if (k >= '0' && k <= '9' && pin.length() < 8) { pin += k; beep(20); pinScreen(); }
    else if (k == 'C' && pin.length()) { pin.remove(pin.length() - 1); pinScreen(); }
    else if (k == '#' && pin.length() >= 4) publishScan(pendingUid, pin);
    else if (k == '*') { state = ST_IDLE; idleScreen(); }
  }

  if (state == ST_ENTER_PIN && now - stateSince > PIN_TIMEOUT_MS) { state = ST_IDLE; idleScreen(); }
  if ((state == ST_WAIT_REPLY || state == ST_WAIT_FACE_CAM) && now - stateSince > REPLY_TIMEOUT_MS) {
    errCount++;
    drawScreen(C_ERR, "MAT KET NOI BRIDGE", "Khong nhan duoc phan hoi", "Kiem tra scripts/wokwi_bridge.py", "va FastAPI server :8000");
    beep(300, 600);
    state = ST_SHOW; showUntil = now + 3500;
  }
  if (state == ST_SHOW && now > showUntil) { state = ST_IDLE; idleScreen(); }

  if (state == ST_IDLE && mqtt.connected()) {
    String uid = readUid();
    if (uid.length() && !(uid == lastUid && now - lastCardAt < SAME_CARD_MS)) {
      lastUid = uid; lastCardAt = now;
      pendingUid = uid;
      Serial.println("The: " + uid);
      publishScan(uid, "");
    }
  }
  delay(10);
}
