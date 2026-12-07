#include <Arduino.h>
#include "../../../../firmware/shared/wifi_connectivity.h"

// ============================================================================
// ESP32 SG90 Büyük Servo (5 Kutu Kanal Yönlendirme) + Opsiyonel MG995 Kapak
// Sarsıntısız Yumuşak Rampa (Hızlanma/Yavaşlama) Kontrol Yazılımı
// ============================================================================
static const int CHUTE_CHANNEL = 0;   // SG90 Kanal servosu LEDC kanalı
static const int LID_CHANNEL   = 1;   // Opsiyonel MG995 Kapak servosu LEDC kanalı
static const int PWM_FREQ      = 50;  // 50 Hz (20.000 us)
static const int PWM_RES       = 16;  // 16-bit çözünürlük

// Pin ve durum değişkenleri
int chutePin = 25;             // SG90 sinyal pini (Varsayılan GPIO 26, ekrandan P25 vb. seçilebilir)
int lidPin   = 26;             // Birlikte test için MG995 kapak pini (Varsayılan GPIO 25)

bool chuteArmed = false;
bool lidArmed   = false;

int chuteAngle   = 90;         // SG90 mevcut açı (90 = Merkez / Kutu 3)
int chutePulseUs = 0;
int activeBin    = 3;          // 1..5 (0 = manuel açı)

// 5 Kutu kalibrasyon açıları (Varsayılan: Merkez 90°, komşular 16° aralıklı: 58, 74, 90, 106, 122)
int binAngles[5] = {58, 74, 90, 106, 122};

// SG90 darbe sınırları ve hız ayarları
int minPulseUs    = 500;       // 0 derece darbe genişliği (us)
int maxPulseUs    = 2400;      // 180 derece darbe genişliği (us)
int stepDelayMs   = 22;        // 1 derece adım gecikmesi (ms) - 65cm kanalın savrulmaması için
bool holdPosition = false;     // Hedefe varınca PWM açık kalsın mı? (false = 600ms sonra sinyali keser, ısınmayı/titremeyi önler)

// Opsiyonel MG995 kapak açıları (Dünkü kalibrasyon değerleriyle uyumlu)
int lidClosedAngle = 90;
int lidOpenAngle   = 90;
int lidHoldMs      = 3000;
int lidAngle = 90;
int lidStepMs = 20;
bool lidHoldClose = false;
int lidPulseUs = 0;

String stateText = "HAZIR (BEKLEMEDE)";

// HC-SR04 Pin Eşlemesi (0: Giriş, 1..5: Kutu 1..5)
static const int SENSOR_TRIG[6] = {13, 14, 18, 19, 21, 22};
static const int SENSOR_ECHO[6] = {34, 35, 36, 39, 32, 33};
bool sensorMeasured[6] = {false, false, false, false, false, false};
bool sensorValid[6] = {false, false, false, false, false, false};
float sensorCm[6] = {0, 0, 0, 0, 0, 0};
unsigned long sensorEchoUs[6] = {0, 0, 0, 0, 0, 0};
uint32_t sensorSeq[6] = {0, 0, 0, 0, 0, 0};

void measureOneSensor(int idx) {
  if (idx < 0 || idx > 5) return;
  float vals[3];
  unsigned long echoes[3];
  int okCount = 0;
  for (int attempt = 0; attempt < 3; ++attempt) {
    digitalWrite(SENSOR_TRIG[idx], LOW);
    delayMicroseconds(3);
    digitalWrite(SENSOR_TRIG[idx], HIGH);
    delayMicroseconds(10);
    digitalWrite(SENSOR_TRIG[idx], LOW);
    unsigned long dur = pulseIn(SENSOR_ECHO[idx], HIGH, 30000UL);
    if (dur > 0) {
      float cm = dur * 0.0343f / 2.0f;
      if (cm >= 2.0f && cm <= 400.0f) {
        vals[okCount] = cm;
        echoes[okCount] = dur;
        okCount++;
      }
    }
    if (attempt < 2) delay(35);
  }
  sensorMeasured[idx] = true;
  sensorSeq[idx]++;
  if (okCount == 0) {
    sensorValid[idx] = false;
    sensorCm[idx] = 0.0f;
    sensorEchoUs[idx] = 0;
  } else if (okCount == 1) {
    sensorValid[idx] = true;
    sensorCm[idx] = vals[0];
    sensorEchoUs[idx] = echoes[0];
  } else if (okCount == 2) {
    sensorValid[idx] = true;
    sensorCm[idx] = (vals[0] + vals[1]) * 0.5f;
    sensorEchoUs[idx] = (echoes[0] + echoes[1]) / 2UL;
  } else {
    // 3 okumanın ortancası (median)
    for (int i = 0; i < 2; ++i) {
      for (int j = i + 1; j < 3; ++j) {
        if (vals[j] < vals[i]) {
          float tc = vals[i]; vals[i] = vals[j]; vals[j] = tc;
          unsigned long te = echoes[i]; echoes[i] = echoes[j]; echoes[j] = te;
        }
      }
    }
    sensorValid[idx] = true;
    sensorCm[idx] = vals[1];
    sensorEchoUs[idx] = echoes[1];
  }
}

int angleToUs(int angle) {
  angle = constrain(angle, 0, 180);
  return map(angle, 0, 180, minPulseUs, maxPulseUs);
}

void writeChuteAngle(int angle) {
  angle = constrain(angle, 0, 180);
  chuteAngle = angle;
  chutePulseUs = angleToUs(angle);
  if (!chuteArmed) {
    ledcAttachPin(chutePin, CHUTE_CHANNEL);
    chuteArmed = true;
  }
  uint32_t duty = (uint32_t)((chutePulseUs * 65535UL) / 20000UL);
  ledcWrite(CHUTE_CHANNEL, duty);
}

void writeLidAngle(int angle) {
  lidAngle = constrain(angle, 0, 180);
  angle = constrain(angle, 0, 180);
  int us = map(angle, 0, 180, 500, 2400);
  lidPulseUs = us;
  if (!lidArmed) {
    ledcAttachPin(lidPin, LID_CHANNEL);
    lidArmed = true;
  }
  uint32_t duty = (uint32_t)((us * 65535UL) / 20000UL);
  ledcWrite(LID_CHANNEL, duty);
}

void stopAll() {
  ledcWrite(CHUTE_CHANNEL, 0);
  ledcWrite(LID_CHANNEL, 0);
  chutePulseUs = 0;
  chuteArmed = false;
  lidArmed = false;
  lidPulseUs = 0;
  stateText = "DURDURULDU (SINYAL KAPALI)";
}

void stopChuteOnly() {
  ledcWrite(CHUTE_CHANNEL, 0);
  chutePulseUs = 0;
  chuteArmed = false;
}

void sendStatus() {
  Serial.print("{\"type\":\"status\",\"fw\":\"BTU_SERVO_ROLES_V4\",\"pin\":");
  Serial.print(chutePin);
  Serial.print(",\"lid_pin\":");
  Serial.print(lidPin);
  Serial.print(",\"armed\":");
  Serial.print(chuteArmed ? "true" : "false");
  Serial.print(",\"angle\":");
  Serial.print(chuteAngle);
  Serial.print(",\"pulse_us\":");
  Serial.print(chutePulseUs);
  Serial.print(",\"active_bin\":");
  Serial.print(activeBin);
  Serial.print(",\"bins\":[");
  for (int i = 0; i < 5; i++) {
    Serial.print(binAngles[i]);
    if (i < 4) Serial.print(",");
  }
  Serial.print("],\"step_ms\":");
  Serial.print(stepDelayMs);
  Serial.print(",\"hold_pos\":");
  Serial.print(holdPosition ? "true" : "false");
  Serial.print(",\"min_us\":");
  Serial.print(minPulseUs);
  Serial.print(",\"max_us\":");
  Serial.print(maxPulseUs);
  Serial.print(",\"lid_closed\":");
  Serial.print(lidClosedAngle);
  Serial.print(",\"lid_open\":");
  Serial.print(lidOpenAngle);
  Serial.print(",\"lid_hold_ms\":");
  Serial.print(lidHoldMs);
  Serial.print(",\"lid_angle\":"); Serial.print(lidAngle);
  Serial.print(",\"lid_pulse_us\":"); Serial.print(lidPulseUs);
  Serial.print(",\"lid_step_ms\":"); Serial.print(lidStepMs);
  Serial.print(",\"lid_hold_close\":"); Serial.print(lidHoldClose ? "true" : "false");
  Serial.print(",\"sensors\":{");
  bool firstSens = true;
  for (int i = 0; i < 6; ++i) {
    if (!sensorMeasured[i]) continue;
    if (!firstSens) Serial.print(",");
    firstSens = false;
    Serial.print("\""); Serial.print(i); Serial.print("\":{\"valid\":");
    Serial.print(sensorValid[i] ? "true" : "false");
    Serial.print(",\"cm\":");
    if (sensorValid[i]) Serial.print(sensorCm[i], 1);
    else Serial.print("null");
    Serial.print(",\"echo_us\":"); Serial.print(sensorEchoUs[i]);
    Serial.print(",\"seq\":"); Serial.print(sensorSeq[i]);
    Serial.print("}");
  }
  Serial.print("}");
  BtuWifi::appendJson();
  Serial.print(",\"state\":\"");
  Serial.print(stateText);
  Serial.println("\"}");
}

bool checkAbort() {
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.equalsIgnoreCase("STOP")) {
      stopAll();
      sendStatus();
      return true;
    }
  }
  return false;
}

// 65 cm kanalın sarsılmaması için yumuşak kalkış ve yumuşak duruşlu (Rampa) hareket
bool moveChuteSmooth(int targetAngle) {
  targetAngle = constrain(targetAngle, 0, 180);

  if (!chuteArmed) {
    writeChuteAngle(chuteAngle);
    delay(30);
  }

  int startAngle = chuteAngle;
  int totalDist = abs(targetAngle - startAngle);
  if (totalDist == 0) {
    writeChuteAngle(targetAngle);
    return true;
  }

  int dir = (targetAngle > startAngle) ? 1 : -1;
  for (int step = 1; step <= totalDist; step++) {
    if (checkAbort()) return false;
    int a = startAngle + step * dir;
    writeChuteAngle(a);

    // İlk 6 derece ve son 6 derecede sarsıntıyı önlemek için yumuşak yavaşlatma (ease-in / ease-out)
    int distFromEdge = min(step, totalDist - step);
    int dMs = stepDelayMs;
    if (distFromEdge < 6) {
      dMs = stepDelayMs + (6 - distFromEdge) * 4;
    }
    delay(constrain(dMs, 4, 120));
  }

  if (!holdPosition) {
    // Kanalın yerine tam oturması için 550 ms bekle, sonra motorun titrememesi/ısınmaması için PWM'i kes
    uint32_t settleStart = millis();
    while (millis() - settleStart < 550) {
      if (checkAbort()) return false;
      delay(20);
    }
    stopChuteOnly();
  }
  return true;
}

// Called only after closing ramp: hold target for 5 seconds, then release.
bool finishLidClose() {
  if (lidHoldClose) return true; // Explicit continuous-hold override.
  stateText = "KAPALI HEDEFTE 5 SN TUTULUYOR";
  sendStatus();
  uint32_t started = millis();
  while (millis() - started < 5000UL) {
    if (checkAbort()) return false;
    delay(10);
  }
  ledcWrite(LID_CHANNEL, 0);
  lidArmed = false;
  lidPulseUs = 0;
  return true;
}

bool moveLidSmooth(int fromAngle, int toAngle, int dMs) {
  fromAngle = constrain(fromAngle, 0, 180);
  toAngle = constrain(toAngle, 0, 180);
  if (fromAngle < toAngle) {
    for (int a = fromAngle; a <= toAngle; a++) {
      if (checkAbort()) return false;
      writeLidAngle(a);
      delay(dMs);
    }
  } else {
    for (int a = fromAngle; a >= toAngle; a--) {
      if (checkAbort()) return false;
      writeLidAngle(a);
      delay(dMs);
    }
  }
  return true;
}

// 5 Kutuyu Sırayla Gezme Testi (1 -> 2 -> 3 -> 4 -> 5 -> 3 Merkez)
void runSweepTest() {
  const int order[6] = {1, 2, 3, 4, 5, 3};
  for (int i = 0; i < 6; i++) {
    int b = order[i];
    activeBin = b;
    stateText = String("TARAMA TESTI: KUTU ") + String(b) + String(" GIDILIYOR...");
    sendStatus();
    if (!moveChuteSmooth(binAngles[b - 1])) return;

    stateText = String("TARAMA TESTI: KUTU ") + String(b) + String(" HIZALANDI");
    sendStatus();

    uint32_t t0 = millis();
    while (millis() - t0 < 1400) {
      if (checkAbort()) return;
      delay(25);
    }
  }
  stateText = "TARAMA TAMAMLANDI (KUTU 3 MERKEZ)";
  sendStatus();
}

// Tam Otomatik Ayırma Senaryosu: Kanalı Kutuya Çevir -> Kapağı Aç -> 3 sn Bekle -> Kapağı Kapat
void runSortToBin(int binNum) {
  if (binNum < 1 || binNum > 5) return;
  if (lidClosedAngle == lidOpenAngle) { stateText = "ONCE MG995 KAPAK HEDEFLERINI AYARLAYIN"; sendStatus(); return; }
  activeBin = binNum;
  stateText = String("KANAL KUTU ") + String(binNum) + String("'E YONLENIYOR...");
  sendStatus();
  if (!moveChuteSmooth(binAngles[binNum - 1])) return;

  // Sarsıntı sönümleme beklemesi
  delay(350);

  stateText = String("KUTU ") + String(binNum) + String(" HAZIR -> KAPAK ACILIYOR...");
  sendStatus();
  if (!moveLidSmooth(lidAngle, lidOpenAngle, lidStepMs)) return;

  stateText = String("NESNE DUSUYOR (3 SN BEKLENIYOR)...");
  sendStatus();
  uint32_t w0 = millis();
  while (millis() - w0 < (uint32_t)lidHoldMs) {
    if (checkAbort()) return;
    delay(25);
  }

  stateText = "KAPAK KAPATILIYOR...";
  sendStatus();
  if (!moveLidSmooth(lidAngle, lidClosedAngle, lidStepMs)) return;

  if (!finishLidClose()) return;
  stateText = String("ISLEM TAMAMLANDI (KUTU ") + String(binNum) + String(")");
  sendStatus();
}

void handleCommand(String line) {
  line.trim();
  if (line.length() == 0) return;

  if (line.equalsIgnoreCase("STATUS")) {
    sendStatus();
  }
  else if (line.equalsIgnoreCase("STOP")) {
    stopAll();
    sendStatus();
  }
  else if (line.startsWith("LIDCONFIG ")) {
    int c,o,h,d,t;
    if (sscanf(line.c_str(), "LIDCONFIG %d %d %d %d %d", &c,&o,&h,&d,&t)==5) {
      lidClosedAngle=constrain(c,0,180); lidOpenAngle=constrain(o,0,180);
      lidHoldMs=constrain(h,500,15000); lidStepMs=constrain(d,4,100); lidHoldClose=(t!=0);
    }
    stateText="KAPAK AYARLARI KAYDEDILDI"; sendStatus();
  }
  else if (line == "LIDCYCLE") {
    if (lidClosedAngle==lidOpenAngle) { stateText="ONCE KAPAK HEDEFLERINI AYARLAYIN"; sendStatus(); return; }
    stateText="KAPAK ACILIYOR..."; sendStatus();
    if (!moveLidSmooth(lidAngle,lidOpenAngle,lidStepMs)) return;
    stateText="NESNE DUSUYOR (BEKLENIYOR)..."; sendStatus();
    uint32_t start=millis();
    while(millis()-start<(uint32_t)lidHoldMs) { if(checkAbort()) return; delay(10); }
    stateText="KAPAK KAPATILIYOR..."; sendStatus();
    if (!moveLidSmooth(lidAngle,lidClosedAngle,lidStepMs)) return;
    if (!finishLidClose()) return;
    stateText="KAPAK CEVRIMI TAMAMLANDI"; sendStatus();
  }
  else if (line == "LIDOPEN" || line == "LIDCLOSE" || line.startsWith("LIDGOTO ")) {
    int target = line == "LIDOPEN" ? lidOpenAngle : lidClosedAngle;
    if (line.startsWith("LIDGOTO ")) target=constrain(line.substring(8).toInt(),0,180);
    if (!moveLidSmooth(lidAngle,target,lidStepMs)) return;
    if (line=="LIDCLOSE" && !finishLidClose()) return;
    stateText="MG995 KAPAK HEDEFI GONDERILDI"; sendStatus();
  }
  else if (line.startsWith("BIN ")) {
    int b = line.substring(4).toInt();
    if (b >= 1 && b <= 5) {
      activeBin = b;
      stateText = String("KUTU ") + String(b) + String("'E YONLENIYOR...");
      sendStatus();
      if (moveChuteSmooth(binAngles[b - 1])) {
        stateText = String("KUTU ") + String(b) + String(" HIZALANDI") + (holdPosition ? " (TUTULUYOR)" : " (DINLENMEDE)");
        sendStatus();
      }
    }
  }
  else if (line.startsWith("GOTO ")) {
    int target = line.substring(5).toInt();
    activeBin = 0;
    stateText = String("MANUEL ACIYA GIDILIYOR (") + String(target) + String("°)...");
    sendStatus();
    if (moveChuteSmooth(target)) {
      stateText = String("MANUEL KONUMDA (") + String(chuteAngle) + String("°)");
      sendStatus();
    }
  }
  else if (line.startsWith("SAVEBIN ")) {
    // Format: SAVEBIN <bin 1..5> <angle 0..180>
    int b, a;
    if (sscanf(line.c_str(), "SAVEBIN %d %d", &b, &a) == 2) {
      if (b >= 1 && b <= 5) {
        binAngles[b - 1] = constrain(a, 0, 180);
        activeBin = b;
        stateText = String("KUTU ") + String(b) + String(" ACISI KAYDEDILDI (") + String(binAngles[b - 1]) + String("°)");
      }
    }
    sendStatus();
  }
  else if (line.startsWith("SETBINS ")) {
    int b1, b2, b3, b4, b5;
    if (sscanf(line.c_str(), "SETBINS %d %d %d %d %d", &b1, &b2, &b3, &b4, &b5) == 5) {
      binAngles[0] = constrain(b1, 0, 180);
      binAngles[1] = constrain(b2, 0, 180);
      binAngles[2] = constrain(b3, 0, 180);
      binAngles[3] = constrain(b4, 0, 180);
      binAngles[4] = constrain(b5, 0, 180);
      stateText = "5 KUTU ACILARI GUNCELLENDI";
    }
    sendStatus();
  }
  else if (line.startsWith("CONFIG ")) {
    // Format: CONFIG <stepMs> <holdPos:0/1> <minUs> <maxUs> <lidClosed> <lidOpen> <lidHoldMs>
    int sMs, hPos, minU, maxU, lC, lO, lH;
    int n = sscanf(line.c_str(), "CONFIG %d %d %d %d %d %d %d", &sMs, &hPos, &minU, &maxU, &lC, &lO, &lH);
    if (n >= 4) {
      stepDelayMs = constrain(sMs, 4, 100);
      holdPosition = (hPos != 0);
      minPulseUs = constrain(minU, 400, 1200);
      maxPulseUs = constrain(maxU, 1800, 2600);
      if (!holdPosition && chuteArmed) {
        stopChuteOnly();
      }
    }
    if (n >= 7) {
      lidClosedAngle = constrain(lC, 0, 180);
      lidOpenAngle = constrain(lO, 0, 180);
      lidHoldMs = constrain(lH, 500, 15000);
    }
    stateText = "AYARLAR UYGULANDI";
    sendStatus();
  }
  else if (line.startsWith("PINS ")) {
    int cPin, lPin;
    if (sscanf(line.c_str(), "PINS %d %d", &cPin, &lPin) == 2) {
      if (cPin >= 0 && cPin <= 33 && lPin >= 0 && lPin <= 33 && cPin != lPin) {
        stopAll();
        ledcDetachPin(chutePin);
        ledcDetachPin(lidPin);
        chutePin = cPin;
        lidPin = lPin;
        ledcAttachPin(chutePin, CHUTE_CHANNEL);
        ledcAttachPin(lidPin, LID_CHANNEL);
        stateText = "PIN AYARLARI DEGISTIRILDI";
      }
    }
    sendStatus();
  }
  else if (line.equalsIgnoreCase("SWEEP")) {
    runSweepTest();
  }
  else if (line.startsWith("SORT ")) {
    int b = line.substring(5).toInt();
    runSortToBin(b);
  }
  else if (line.startsWith("MEASURE ")) {
    int idx = line.substring(8).toInt();
    if (idx >= 0 && idx <= 5) {
      measureOneSensor(idx);
      stateText = String("SENSOR ") + String(idx) + (sensorValid[idx] ? " OLCULDU" : " YANKI YOK");
    }
    sendStatus();
  }
  else if (line.startsWith("MEASURESET ")) {
    int mask = line.substring(11).toInt();
    bool first = true;
    for (int i = 0; i <= 5; ++i) {
      if (mask & (1 << i)) {
        if (!first) delay(65);
        first = false;
        measureOneSensor(i);
      }
    }
    stateText = "SENSORLER OLCULDU";
    sendStatus();
  }
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 6; ++i) {
    pinMode(SENSOR_TRIG[i], OUTPUT);
    digitalWrite(SENSOR_TRIG[i], LOW);
    pinMode(SENSOR_ECHO[i], INPUT);
  }
  ledcSetup(CHUTE_CHANNEL, PWM_FREQ, PWM_RES);
  ledcSetup(LID_CHANNEL, PWM_FREQ, PWM_RES);
  ledcAttachPin(chutePin, CHUTE_CHANNEL);
  ledcAttachPin(lidPin, LID_CHANNEL);
  ledcWrite(CHUTE_CHANNEL, 0);
  ledcWrite(LID_CHANNEL, 0);
  BtuWifi::begin("controller");
  delay(200);
  sendStatus();
}

void loop() {
  BtuWifi::tick();
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    handleCommand(line);
  }
  delay(10);
}
