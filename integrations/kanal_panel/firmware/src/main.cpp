#include <Arduino.h>
#if defined(BTU_WIFI_CONNECTIVITY)
#include <WiFi.h>
#include <WebServer.h>
#endif
#include "wifi_connectivity.h"

void handleCommand(String line);
static volatile bool wifiStopRequested = false;

static const int CHUTE_CHANNEL = 0;
static const int LID_CHANNEL = 1;
static const int LID2_CHANNEL = 2;
static const int PWM_FREQ = 50;
static const int PWM_RES = 16;

int chutePin = 25;
int lidPin = 26;
int lid2Pin = 27;
bool chuteArmed = false;
bool lidArmed = false;
int chuteAngle = 90;
int chutePulseUs = 0;
int activeBin = 3;
int binAngles[5] = {30, 60, 90, 120, 150};
int minPulseUs = 500;
int maxPulseUs = 2400;
int stepDelayMs = 5;
bool holdPosition = false;

int lidClosedAngle = 60;
int lidOpenAngle = 130;
int lid2ClosedAngle = 60;
int lid2OpenAngle = 130;
int lidHoldMs = 3000;
int lidAngle = 60;
int lid2Angle = 60;
int lidStepMs = 10;
bool lidHoldClose = true;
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
    unsigned long dur = pulseIn(SENSOR_ECHO[idx], HIGH, 26000UL);
    if (dur > 0) {
      float cm = dur * 0.0343f / 2.0f;
      if (cm >= 2.0f && cm <= 400.0f) {
        vals[okCount] = cm;
        echoes[okCount] = dur;
        okCount++;
      }
    }
    if (attempt < 2) delay(28);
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

void writeLidAngles(int a1, int a2, int mask = 3) {
  lidAngle = constrain(a1, 0, 180);
  lid2Angle = constrain(a2, 0, 180);
  lidPulseUs = angleToUs(lidAngle);
  if (!lidArmed) {
    ledcAttachPin(lidPin, LID_CHANNEL);
    ledcAttachPin(lid2Pin, LID2_CHANNEL);
    lidArmed = true;
  }
  if (mask & 1) ledcWrite(LID_CHANNEL, (uint32_t)((angleToUs(lidAngle) * 65535UL) / 20000UL));
  if (mask & 2) ledcWrite(LID2_CHANNEL, (uint32_t)((angleToUs(lid2Angle) * 65535UL) / 20000UL));
}

void stopChute() {
  ledcWrite(CHUTE_CHANNEL, 0);
  ledcWrite(LID_CHANNEL, 0);
  ledcWrite(LID2_CHANNEL, 0);
  chutePulseUs = 0;
  chuteArmed = false;
  lidPulseUs = 0;
  lidArmed = false;
  stateText = "DURDURULDU (SINYAL KAPALI)";
}

String buildStatusJson() {
  String s = "{\"type\":\"status\",\"fw\":\"BTU_KANAL_V1\",\"pin\":";
  s += String(chutePin);
  s += ",\"armed\":";
  s += (chuteArmed ? "true" : "false");
  s += ",\"angle\":";
  s += String(chuteAngle);
  s += ",\"pulse_us\":";
  s += String(chutePulseUs);
  s += ",\"active_bin\":";
  s += String(activeBin);
  s += ",\"bins\":[";
  for (int i = 0; i < 5; i++) {
    s += String(binAngles[i]);
    if (i < 4) s += ",";
  }
  s += "],\"step_ms\":";
  s += String(stepDelayMs);
  s += ",\"sensors\":{";
  bool firstSens = true;
  for (int i = 0; i < 6; ++i) {
    if (!sensorMeasured[i]) continue;
    if (!firstSens) s += ",";
    firstSens = false;
    s += "\"";
    s += String(i);
    s += "\":{\"valid\":";
    s += (sensorValid[i] ? "true" : "false");
    s += ",\"cm\":";
    if (sensorValid[i]) s += String(sensorCm[i], 1);
    else s += "null";
    s += ",\"echo_us\":";
    s += String(sensorEchoUs[i]);
    s += ",\"seq\":";
    s += String(sensorSeq[i]);
    s += "}";
  }
  s += "}";
#if defined(BTU_WIFI_CONNECTIVITY)
  s += ",\"wifi_connected\":";
  s += (WiFi.status() == WL_CONNECTED ? "true" : "false");
  s += ",\"wifi_ip\":\"";
  s += WiFi.localIP().toString();
  s += "\"";
#endif
  s += ",\"state\":\"";
  s += stateText;
  s += "\"}";
  return s;
}

void sendStatus() {
  Serial.println(buildStatusJson());
}

bool checkAbort() {
  if (wifiStopRequested) {
    wifiStopRequested = false;
    stopChute();
    sendStatus();
    return true;
  }
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.equalsIgnoreCase("STOP")) {
      stopChute();
      sendStatus();
      return true;
    }
  }
  return false;
}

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
    writeChuteAngle(startAngle + step * dir);
    int distFromEdge = min(step, totalDist - step);
    int dMs = stepDelayMs + (distFromEdge < 6 ? (6 - distFromEdge) * 4 : 0);
    delay(constrain(dMs, 4, 120));
  }
  if (!holdPosition) {
    uint32_t t0 = millis();
    while (millis() - t0 < 550) {
      if (checkAbort()) return false;
      delay(20);
    }
    ledcWrite(CHUTE_CHANNEL, 0);
    chutePulseUs = 0;
    chuteArmed = false;
  }
  return true;
}

bool moveLidDualSmooth(int from1, int to1, int from2, int to2, int dMs, int mask = 3) {
  from1 = constrain(from1, 0, 180); to1 = constrain(to1, 0, 180);
  from2 = constrain(from2, 0, 180); to2 = constrain(to2, 0, 180);
  int steps1 = (mask & 1) ? abs(to1 - from1) : 0;
  int steps2 = (mask & 2) ? abs(to2 - from2) : 0;
  int total = max(steps1, steps2);
  if (total == 0) {
    writeLidAngles(to1, to2, mask);
    return true;
  }
  for (int i = 1; i <= total; i++) {
    if (checkAbort()) return false;
    int a1 = from1 + ((to1 - from1) * i) / total;
    int a2 = from2 + ((to2 - from2) * i) / total;
    writeLidAngles(a1, a2, mask);
    delay(constrain(dMs, 4, 100));
  }
  return true;
}

bool finishLidClose() {
  if (lidHoldClose) return true;
  stateText = "KAPALI HEDEFTE 5 SN TUTULUYOR";
  sendStatus();
  uint32_t t0 = millis();
  while (millis() - t0 < 5000UL) {
    if (checkAbort()) return false;
    delay(10);
  }
  ledcWrite(LID_CHANNEL, 0);
  ledcWrite(LID2_CHANNEL, 0);
  lidArmed = false;
  lidPulseUs = 0;
  return true;
}

void runSweepTest() {
  const int order[6] = {1, 2, 3, 4, 5, 3};
  for (int i = 0; i < 6; i++) {
    int b = order[i];
    activeBin = b;
    stateText = String("TARAMA: KUTU ") + String(b) + String("...");
    sendStatus();
    if (!moveChuteSmooth(binAngles[b - 1])) return;
    uint32_t w0 = millis();
    while (millis() - w0 < 700) {
      if (checkAbort()) return;
      delay(20);
    }
  }
  stateText = "TARAMA TAMAMLANDI (KUTU 3 MERKEZ)";
  sendStatus();
}

void handleCommand(String line) {
  line.trim();
  if (line.length() == 0) return;

  if (line.equalsIgnoreCase("STATUS")) {
    sendStatus();
  } else if (line.equalsIgnoreCase("STOP")) {
    stopChute();
    sendStatus();
  } else if (line.startsWith("BIN ")) {
    int b = line.substring(4).toInt();
    if (b >= 1 && b <= 5) {
      activeBin = b;
      stateText = String("KUTU ") + String(b) + String("'E YONLENIYOR...");
      sendStatus();
      if (moveChuteSmooth(binAngles[b - 1])) {
        stateText = String("KUTU ") + String(b) + String(" HIZALANDI");
        sendStatus();
      }
    }
  } else if (line.startsWith("SETBINS ")) {
    int a1, a2, a3, a4, a5;
    if (sscanf(line.c_str(), "SETBINS %d %d %d %d %d", &a1, &a2, &a3, &a4, &a5) == 5) {
      int arr[5] = {a1, a2, a3, a4, a5};
      for (int i = 0; i < 5; i++) binAngles[i] = constrain(arr[i], 0, 180);
      stateText = "5 KUTU ACILARI KAYDEDILDI";
    }
    sendStatus();
  } else if (line.startsWith("SETSTEP ")) {
    int ms;
    if (sscanf(line.c_str(), "SETSTEP %d", &ms) == 1) {
      stepDelayMs = constrain(ms, 1, 100);
      stateText = String("HIZ AYARLANDI (") + String(stepDelayMs) + " ms)";
    }
    sendStatus();
  } else if (line.equalsIgnoreCase("SWEEP")) {
    runSweepTest();
  } else if (line.startsWith("LIDCONFIG ")) {
    int c, o, h, d, t;
    if (sscanf(line.c_str(), "LIDCONFIG %d %d %d %d %d", &c, &o, &h, &d, &t) == 5) {
      lidClosedAngle = constrain(c, 0, 180);
      lidOpenAngle = constrain(o, 0, 180);
      lidHoldMs = constrain(h, 500, 15000);
      lidStepMs = constrain(d, 4, 100);
      lidHoldClose = (t != 0);
    }
    stateText = "KAPAK AYARLARI KAYDEDILDI";
    sendStatus();
  } else if (line.startsWith("LID2CONFIG ")) {
    int c2, o2;
    if (sscanf(line.c_str(), "LID2CONFIG %d %d", &c2, &o2) == 2) {
      lid2ClosedAngle = constrain(c2, 0, 180);
      lid2OpenAngle = constrain(o2, 0, 180);
    }
    stateText = "P27 KAPAK AYARLARI KAYDEDILDI";
    sendStatus();
  } else if (line.equalsIgnoreCase("LIDCYCLE") || line.equalsIgnoreCase("LID1CYCLE") || line.equalsIgnoreCase("LID2CYCLE")) {
    int mask = line.equalsIgnoreCase("LID1CYCLE") ? 1 : (line.equalsIgnoreCase("LID2CYCLE") ? 2 : 3);
    stateText = "KAPAK ACILIYOR...";
    sendStatus();
    if (!moveLidDualSmooth(lidAngle, lidOpenAngle, lid2Angle, lid2OpenAngle, lidStepMs, mask)) return;
    stateText = "BEKLENIYOR...";
    sendStatus();
    uint32_t w0 = millis();
    while (millis() - w0 < (uint32_t)lidHoldMs) {
      if (checkAbort()) return;
      delay(15);
    }
    stateText = "KAPAK KAPATILIYOR...";
    sendStatus();
    if (!moveLidDualSmooth(lidAngle, lidClosedAngle, lid2Angle, lid2ClosedAngle, lidStepMs, mask)) return;
    if (!finishLidClose()) return;
    stateText = "KAPAK CEVRIMI TAMAMLANDI";
    sendStatus();
  } else if (line.equalsIgnoreCase("LIDOPEN") || line.equalsIgnoreCase("LIDCLOSE")) {
    int t1 = line.equalsIgnoreCase("LIDOPEN") ? lidOpenAngle : lidClosedAngle;
    int t2 = line.equalsIgnoreCase("LIDOPEN") ? lid2OpenAngle : lid2ClosedAngle;
    if (!moveLidDualSmooth(lidAngle, t1, lid2Angle, t2, lidStepMs, 3)) return;
    if (line.equalsIgnoreCase("LIDCLOSE") && !finishLidClose()) return;
    stateText = "KAPAK HEDEFI GONDERILDI";
    sendStatus();
  } else if (line.startsWith("MEASURE ")) {
    int idx = line.substring(8).toInt();
    if (idx >= 0 && idx <= 5) {
      measureOneSensor(idx);
      stateText = String("SENSOR ") + String(idx) + (sensorValid[idx] ? " OLCULDU" : " YANKI YOK");
    }
    sendStatus();
  } else if (line.startsWith("MEASURESET ")) {
    int mask = line.substring(11).toInt();
    bool first = true;
    for (int i = 0; i <= 5; ++i) {
      if (mask & (1 << i)) {
        if (!first) delay(45);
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
  ledcSetup(LID2_CHANNEL, PWM_FREQ, PWM_RES);
  ledcAttachPin(chutePin, CHUTE_CHANNEL);
  ledcAttachPin(lidPin, LID_CHANNEL);
  ledcAttachPin(lid2Pin, LID2_CHANNEL);
  ledcWrite(CHUTE_CHANNEL, 0);
  ledcWrite(LID_CHANNEL, 0);
  ledcWrite(LID2_CHANNEL, 0);
  BtuWifi::begin("controller");
#if defined(BTU_WIFI_CONNECTIVITY) && defined(BTU_WIFI_FULL)
  BtuWifi::http().on("/state", HTTP_GET, []() {
    if (!BtuWifi::checkAuth()) return;
    BtuWifi::http().sendHeader("Cache-Control", "no-store");
    BtuWifi::http().send(200, "application/json", buildStatusJson());
  });
  BtuWifi::http().on("/command", HTTP_POST, []() {
    if (!BtuWifi::checkAuth()) return;
    String cmd = BtuWifi::http().arg("cmd");
    if (cmd.length() == 0) {
      String body = BtuWifi::http().arg("plain");
      body.trim();
      int idx = body.indexOf("\"cmd\"");
      if (idx >= 0) {
        int q1 = body.indexOf('"', idx + 5);
        if (q1 >= 0) q1 = body.indexOf('"', idx + 6);
        int colon = body.indexOf(':', idx + 5);
        int s1 = colon >= 0 ? body.indexOf('"', colon + 1) : -1;
        int s2 = s1 >= 0 ? body.indexOf('"', s1 + 1) : -1;
        if (s1 >= 0 && s2 > s1) cmd = body.substring(s1 + 1, s2);
      } else {
        cmd = body;
      }
    }
    cmd.trim();
    if (cmd.equalsIgnoreCase("STOP")) {
      stopChute();
      sendStatus();
    } else if (cmd.length() > 0) {
      handleCommand(cmd);
    }
    BtuWifi::http().sendHeader("Cache-Control", "no-store");
    BtuWifi::http().send(200, "application/json", buildStatusJson());
  });
#endif
  delay(200);
  sendStatus();
}

void loop() {
  BtuWifi::tick();
  if (Serial.available()) {
    handleCommand(Serial.readStringUntil('\n'));
  }
  delay(10);
}
