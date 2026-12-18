/*
 * FaceAttend-IoT - MACH TONG THE ALL-IN-ONE (2 Man hinh LCD 20x4 I2C sac net)
 *
 * Phan cung tren 1 mach ESP32 DevKit:
 *   1. LCD 1 (0x27 - Nen xanh duong): Hien thi Ket qua cham cong (tu ca Khuon mat AI lan The RFID)
 *   2. LCD 2 (0x26 - Nen xanh la): Hien thi Trang thai he thong (Tram, WiFi, MQTT, OK/ERR, Cua)
 *   3. Cum Camera AI + Anti-Spoofing (qua cau noi MQTT scripts/wokwi_bridge.py):
 *      - Cam bien chuyen dong PIR (GPIO35) hoac phim 'C' chup anh tu webcam may tinh
 *      - Dong goi header nhi phan 16 byte chuan att_codec ('FA', v1, CRC-16)
 *   4. Cum Kiem soat ra vao & Bao dong:
 *      - Dau doc the RFID MFRC522 (SPI CS=5, RST=4) + Ban phim 4x4 nhap PIN
 *      - Relay khoa cua (GPIO16) + Cong tac cua tu (GPIO34) + Coi (GPIO17) + LED bao dong (GPIO2)
 *
 * Ket noi MQTT hai chieu (dong bo ca Web Kiosk / Desktop lan RFID):
 *   python -u scripts/wokwi_bridge.py --topic faceattend-do81edp
 */
#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <SPI.h>
#include <MFRC522.h>
#include <LiquidCrystal_I2C.h>
#include <Keypad.h>

// ======= TOPIC_ID khop tham so --topic cua scripts/wokwi_bridge.py =======
const char *TOPIC_ID  = "faceattend-do81edp";
const char *MQTT_HOST = "broker.hivemq.com";
const char *STATIONS[] = {"station-01", "station-02"};
const uint16_t CAM_DEVICE_ID = 2;

// ---- so do chan ----
#define PIN_SDA 21
#define PIN_SCL 22
#define PIN_RC522_SS 5
#define PIN_RC522_RST 4
#define PIN_SCK 18
#define PIN_MISO 19
#define PIN_MOSI 23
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

const byte ROWS = 4, COLS = 4;
char KEYS[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'},
};
byte rowPins[ROWS] = {PIN_ROW1, PIN_ROW2, PIN_ROW3, PIN_ROW4};
byte colPins[COLS] = {PIN_COL1, PIN_COL2, PIN_COL3, PIN_COL4};

Keypad keypad(makeKeymap(KEYS), rowPins, colPins, ROWS, COLS);
MFRC522 rfid(PIN_RC522_SS, PIN_RC522_RST);
LiquidCrystal_I2C lcdMain(0x27, 20, 4);    // LCD 1: Ket qua cham cong (Xanh duong)
LiquidCrystal_I2C lcdStatus(0x26, 20, 4);  // LCD 2: Trang thai & Thong ke (Xanh la)
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

// ---- Trang thai he thong ----
enum UiState { ST_READY, ST_WAIT_REPLY, ST_PIN, ST_RESULT, ST_DOOR_ALARM };
UiState uiState = ST_READY;

int stationIdx = 0;  // 0 = station-01 (Cua chinh), 1 = station-02 (Phong server)
String curUid = "";
String pinBuf = "";
unsigned long waitReplySince = 0;
unsigned long showResultUntil = 0;
unsigned long unlockUntil = 0;
unsigned long alarmLedUntil = 0;
unsigned long flashLedUntil = 0;
unsigned long lastCamMs = 0;
unsigned long lastDisplayMs = 0;
unsigned long lastHb = 0;
int lastDoor = -1;
int lastPir = LOW;

unsigned long okCount = 0;
unsigned long denyCount = 0;
String lastSource = "SYS";

String mainLines[4] = {"", "", "", ""};
String statusLines[4] = {"", "", "", ""};

const char *DEMO_CARDS[] = {"01:02:03:04", "11:22:33:44", "AA:BB:CC:DD"};
int demoCardIdx = 0;

// ---- In dung 20 ky tu khong xoa toan man de tranh nhap nhay ----
void writeLine20(LiquidCrystal_I2C &lcd, String cache[4], int row, const String &txt) {
  char buf[21];
  int len = txt.length();
  for (int i = 0; i < 20; i++) {
    buf[i] = (i < len) ? txt[i] : ' ';
  }
  buf[20] = '\0';
  String s(buf);
  if (cache[row] == s) return;
  cache[row] = s;
  lcd.setCursor(0, row);
  lcd.print(buf);
}

void drawMain(const String &l0, const String &l1, const String &l2, const String &l3) {
  writeLine20(lcdMain, mainLines, 0, l0);
  writeLine20(lcdMain, mainLines, 1, l1);
  writeLine20(lcdMain, mainLines, 2, l2);
  writeLine20(lcdMain, mainLines, 3, l3);
}

void drawStatus() {
  String l0 = String("TRAM: ") + STATIONS[stationIdx];
  String l1 = String("WIFI:") + (WiFi.status() == WL_CONNECTED ? "OK  " : "WAIT") +
              " MQTT:" + (mqtt.connected() ? "ON" : "--");
  String l2 = String("OK:") + okCount + "  TU CHOI:" + denyCount;
  String doorStr = (digitalRead(PIN_RELAY) == HIGH) ? "MO" : (lastDoor == 1 ? "MO!" : "DONG");
  String l3 = String("CUA:") + doorStr + "  NGUON:" + lastSource;
  writeLine20(lcdStatus, statusLines, 0, l0);
  writeLine20(lcdStatus, statusLines, 1, l1);
  writeLine20(lcdStatus, statusLines, 2, l2);
  writeLine20(lcdStatus, statusLines, 3, l3);
}

void drawReady() {
  uiState = ST_READY;
  drawMain(
    "FACEATTEND-IOT v2",
    "SAN SANG CHAM CONG",
    stationIdx == 0 ? "Quet RFID / Bam C" : "Phong Server: PIN",
    "[A]Tram [C]Cam [D]?"
  );
  drawStatus();
}

void beep(int ms, int freq = 1800) {
  tone(PIN_BUZZER, freq, ms);
}

void unlockDoor(unsigned long ms) {
  digitalWrite(PIN_RELAY, HIGH);
  unlockUntil = millis() + ms;
  drawStatus();
}

// ---- Đóng gói header 16 byte att_codec (CRC-16/CCITT-FALSE) ----
static uint16_t att_crc16(const uint8_t *d, size_t n) {
  uint16_t crc = 0xFFFF;
  for (size_t i = 0; i < n; i++) {
    crc ^= (uint16_t)d[i] << 8;
    for (int b = 0; b < 8; b++) crc = (crc & 0x8000) ? ((crc << 1) ^ 0x1021) : (crc << 1);
  }
  return crc;
}

static void att_pack_header(uint8_t out[16], uint16_t dev, uint32_t ts, uint32_t len, uint8_t flags) {
  out[0] = 0x46; out[1] = 0x41; out[2] = 1; out[3] = flags;
  out[4] = dev & 0xFF; out[5] = dev >> 8;
  for (int i = 0; i < 4; i++) out[6 + i] = (ts >> (8 * i)) & 0xFF;
  for (int i = 0; i < 4; i++) out[10 + i] = (len >> (8 * i)) & 0xFF;
  uint16_t crc = att_crc16(out, 14);
  out[14] = crc & 0xFF; out[15] = crc >> 8;
}

void publishScan(const String &uid, const String &pin = "") {
  StaticJsonDocument<192> doc;
  doc["uid"] = uid;
  if (pin.length()) doc["pin"] = pin;
  String out;
  serializeJson(doc, out);
  String t = String("faceattend/") + TOPIC_ID + "/station/" + STATIONS[stationIdx] + "/scan";
  mqtt.publish(t.c_str(), out.c_str());
  uiState = ST_WAIT_REPLY;
  waitReplySince = millis();
  lastSource = "RFID";
  drawMain(
    String("THE: ") + uid,
    "DANG KIEM TRA...",
    String("Tram: ") + STATIONS[stationIdx],
    "Cho phan hoi server"
  );
  drawStatus();
}

void triggerCameraCapture() {
  if (!mqtt.connected()) return;
  if (millis() - lastCamMs < 2500) return;
  lastCamMs = millis();

  digitalWrite(PIN_FLASH, HIGH);
  flashLedUntil = millis() + 90;

  uint8_t hdr[16];
  att_pack_header(hdr, CAM_DEVICE_ID, (uint32_t)(millis() / 1000), 0, 0x01);
  char hex[33];
  for (int i = 0; i < 16; i++) sprintf(hex + i * 2, "%02x", hdr[i]);
  hex[32] = 0;

  String t = String("faceattend/") + TOPIC_ID + "/trigger";
  String p = String("{\"packet\":\"") + hex + "\",\"source\":\"webcam\"}";
  mqtt.publish(t.c_str(), p.c_str());
  lastSource = "CAM";
  drawMain(
    "CHUP CAMERA AI...",
    "Dang gui anh ve may",
    "chup + chong gia mao",
    "Vui long doi ket qua"
  );
  uiState = ST_WAIT_REPLY;
  waitReplySince = millis();
  drawStatus();
  Serial.printf("Trigger Camera AI: %s\n", hex);
}

void applyDisplayResult(const String &decision, const String &src, String lines[4], unsigned long unlockMs) {
  lastSource = src.length() ? src : "SYS";
  lastDisplayMs = millis();

  if (decision == "GRANTED") {
    okCount++;
    beep(120, 2200);
    if (unlockMs > 0) unlockDoor(unlockMs);
    drawMain(
      lines[0].length() ? lines[0] : "CHAM CONG HOP LE",
      lines[1],
      lines[2],
      lines[3]
    );
    uiState = ST_RESULT;
    showResultUntil = millis() + 6000;
  } else if (decision == "INFO") {
    beep(80, 1400);
    drawMain(
      lines[0].length() ? lines[0] : "THONG BAO CA LAM",
      lines[1],
      lines[2],
      lines[3]
    );
    uiState = ST_RESULT;
    showResultUntil = millis() + 5000;
  } else if (decision == "ALARM") {
    denyCount++;
    digitalWrite(PIN_ALARM_LED, HIGH);
    alarmLedUntil = millis() + 900;
    beep(600, 2600);
    drawMain(
      "! CANH BAO AN NINH !",
      lines[0],
      lines[1],
      "Dong cua lai ngay!"
    );
    uiState = ST_DOOR_ALARM;
    showResultUntil = millis() + 6000;
  } else {
    denyCount++;
    digitalWrite(PIN_ALARM_LED, HIGH);
    alarmLedUntil = millis() + 500;
    beep(380, 650);
    drawMain(
      lines[0].length() ? lines[0] : "CHAM CA KHONG DUOC",
      lines[1],
      lines[2],
      lines[3]
    );
    uiState = ST_RESULT;
    showResultUntil = millis() + 5500;
  }
  drawStatus();
}

void handleMqttMessage(char *topic, byte *payload, unsigned int len) {
  StaticJsonDocument<768> doc;
  if (deserializeJson(doc, payload, len)) return;
  String tp(topic);

  // 1. Kenh dong bo 2 chieu chung (Web Kiosk Face AI / Desktop / ESP32-CAM)
  if (tp.endsWith("/display")) {
    String dec = doc["decision"] | "INFO";
    String src = doc["source"] | "FACE";
    String ls[4] = {"", "", "", ""};
    JsonArray arr = doc["lines"];
    for (int i = 0; i < 4 && i < (int)arr.size(); i++) {
      ls[i] = arr[i].as<const char *>();
    }
    unsigned long ul = doc["unlock_ms"] | 0;
    applyDisplayResult(dec, src, ls, ul);
    return;
  }

  // 2. Ket qua fallback tu kenh Camera /trigger cu
  if (tp.endsWith("/result")) {
    if (millis() - lastDisplayMs < 1500) return;  // Tranh ghi de su kien /display vua toi
    const char *led = doc["led"] | "red";
    const char *st = doc["status"] | "";
    const char *code = doc["code"] | "";
    String ls[4] = {
      String(code[0] ? code : "CHUA RO") + " [CAM]",
      String("TT: ") + st,
      String(led) == "green" ? "CHAM CONG THANH CONG" : "TU CHOI / CHONG GIA",
      ""
    };
    applyDisplayResult(String(led) == "green" ? "GRANTED" : "DENIED", "CAM", ls, String(led) == "green" ? 5000 : 0);
    return;
  }

  // 3. Phan hoi tu tram RFID (/station/<id>/reply)
  String expected = String("faceattend/") + TOPIC_ID + "/station/" + STATIONS[stationIdx] + "/reply";
  if (tp != expected) return;

  String dec = doc["decision"] | "ERROR";
  String ls[4] = {"", "", "", ""};
  JsonArray arr = doc["lines"];
  for (int i = 0; i < 4 && i < (int)arr.size(); i++) {
    ls[i] = arr[i].as<const char *>();
  }

  if (dec == "NEED_PIN") {
    pinBuf = "";
    uiState = ST_PIN;
    drawMain(
      ls[0].length() ? ls[0] : curUid,
      "NHAP MA PIN ROI #",
      "PIN: ",
      "[*] Xoa   [#] Gui"
    );
    beep(60, 1600);
    drawStatus();
  } else {
    applyDisplayResult(dec, "RFID", ls, doc["unlock_ms"] | 0);
  }
}

void ensureMqtt() {
  if (WiFi.status() != WL_CONNECTED || mqtt.connected()) return;
  String cid = String("fa-dual-") + String((uint32_t)ESP.getEfuseMac(), HEX);
  if (mqtt.connect(cid.c_str())) {
    String base = String("faceattend/") + TOPIC_ID;
    mqtt.subscribe((base + "/display").c_str(), 1);
    mqtt.subscribe((base + "/result").c_str(), 1);
    mqtt.subscribe((base + "/station/" + STATIONS[0] + "/reply").c_str(), 1);
    mqtt.subscribe((base + "/station/" + STATIONS[1] + "/reply").c_str(), 1);
    mqtt.publish((base + "/status").c_str(), "{\"online\":true,\"lcd\":\"dual_20x4\"}");
    Serial.printf("MQTT OK, topic %s/display & %s/station/%s\n",
                  base.c_str(), base.c_str(), STATIONS[stationIdx]);
    drawStatus();
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_RELAY, OUTPUT);     digitalWrite(PIN_RELAY, LOW);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_FLASH, OUTPUT);     digitalWrite(PIN_FLASH, LOW);
  pinMode(PIN_ALARM_LED, OUTPUT); digitalWrite(PIN_ALARM_LED, LOW);
  pinMode(PIN_DOOR, INPUT);
  pinMode(PIN_PIR, INPUT);

  Wire.begin(PIN_SDA, PIN_SCL);
  lcdMain.init();   lcdMain.backlight();
  lcdStatus.init(); lcdStatus.backlight();

  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, PIN_RC522_SS);
  rfid.PCD_Init();

  drawMain("KHOI DONG HE THONG", "FaceAttend-IoT v2", "Dang ket noi WiFi...", "Dual LCD 20x4 I2C");
  drawStatus();

  WiFi.begin("Wokwi-GUEST", "", 6);
  for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(250);
  Serial.println(WiFi.status() == WL_CONNECTED ? ("WiFi OK " + WiFi.localIP().toString()) : "WiFi FAILED");

  mqtt.setServer(MQTT_HOST, 1883);
  mqtt.setBufferSize(1024);
  mqtt.setKeepAlive(60);
  mqtt.setSocketTimeout(15);
  mqtt.setCallback(handleMqttMessage);
  ensureMqtt();
  drawReady();
}

void loop() {
  ensureMqtt();
  mqtt.loop();
  unsigned long now = millis();

  if (unlockUntil && now > unlockUntil) {
    digitalWrite(PIN_RELAY, LOW);
    unlockUntil = 0;
    drawStatus();
  }
  if (alarmLedUntil && now > alarmLedUntil) {
    digitalWrite(PIN_ALARM_LED, LOW);
    alarmLedUntil = 0;
  }
  if (flashLedUntil && now > flashLedUntil) {
    digitalWrite(PIN_FLASH, LOW);
    flashLedUntil = 0;
  }
  if (uiState == ST_WAIT_REPLY && now - waitReplySince > 15000) {
    String errLs[4] = {"MAT KET NOI BRIDGE", "Khong nhan phan hoi", "Kiem tra server 8000", "va wokwi_bridge.py"};
    applyDisplayResult("ERROR", lastSource, errLs, 0);
  }
  if ((uiState == ST_RESULT || uiState == ST_DOOR_ALARM) && now > showResultUntil) {
    drawReady();
  }

  // ---- Cam bien chuyen dong PIR -> Chup Camera AI ----
  int pir = digitalRead(PIN_PIR);
  if (pir == HIGH && lastPir == LOW && uiState != ST_PIN) {
    triggerCameraCapture();
  }
  lastPir = pir;

  // ---- Cong tac cua -> Phat hien mo cua trai phep ----
  int door = digitalRead(PIN_DOOR);
  if (door != lastDoor) {
    lastDoor = door;
    String t = String("faceattend/") + TOPIC_ID + "/station/" + STATIONS[stationIdx] + "/door";
    mqtt.publish(t.c_str(), door ? "{\"open\":1}" : "{\"open\":0}");
    drawStatus();
  }

  // ---- Doc the RFID that ----
  if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
    String u = "";
    for (byte i = 0; i < rfid.uid.size; i++) {
      if (i) u += ":";
      if (rfid.uid.uidByte[i] < 0x10) u += "0";
      u += String(rfid.uid.uidByte[i], HEX);
    }
    u.toUpperCase();
    curUid = u;
    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
    publishScan(curUid);
  }

  // ---- Ban phim 4x4 ----
  char k = keypad.getKey();
  if (k) {
    if (uiState == ST_PIN) {
      if (k >= '0' && k <= '9' && pinBuf.length() < 8) {
        pinBuf += k;
        String masked = "PIN: ";
        for (unsigned int i = 0; i < pinBuf.length(); i++) masked += "*";
        writeLine20(lcdMain, mainLines, 2, masked);
        beep(35, 1900);
      } else if (k == '*') {
        pinBuf = "";
        writeLine20(lcdMain, mainLines, 2, "PIN: ");
      } else if (k == '#' && pinBuf.length() >= 4) {
        publishScan(curUid, pinBuf);
      }
    } else if (k == 'A') {
      stationIdx = 1 - stationIdx;
      beep(50, 1500);
      drawReady();
    } else if (k == 'C') {
      triggerCameraCapture();
    } else if (k == 'D') {
      curUid = DEMO_CARDS[demoCardIdx];
      demoCardIdx = (demoCardIdx + 1) % 3;
      publishScan(curUid);
    }
  }

  // ---- Heartbeat moi 15 giay ----
  if (mqtt.connected() && now - lastHb > 15000) {
    lastHb = now;
    String stTopic = String("faceattend/") + TOPIC_ID + "/status";
    mqtt.publish(stTopic.c_str(), "{\"online\":true}");
  }
}
