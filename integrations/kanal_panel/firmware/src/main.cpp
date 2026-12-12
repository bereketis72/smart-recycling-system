#include <Arduino.h>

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
int binAngles[5] = {58, 74, 90, 106, 122};
int minPulseUs = 500;
int maxPulseUs = 2400;
int stepDelayMs = 22;
bool holdPosition = false;

int lidClosedAngle = 180;
int lidOpenAngle = 135;
int lidHoldMs = 3000;
int lidAngle = 180;
int lidStepMs = 50;
bool lidHoldClose = false;
int lidPulseUs = 0;
String stateText = "HAZIR (BEKLEMEDE)";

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

void writeLidAngle(int angle, int mask = 3) {
  lidAngle = constrain(angle, 0, 180);
  lidPulseUs = angleToUs(lidAngle);
  if (!lidArmed) {
    ledcAttachPin(lidPin, LID_CHANNEL);
    ledcAttachPin(lid2Pin, LID2_CHANNEL);
    lidArmed = true;
  }
  uint32_t duty = (uint32_t)((lidPulseUs * 65535UL) / 20000UL);
  if (mask & 1) ledcWrite(LID_CHANNEL, duty);
  if (mask & 2) ledcWrite(LID2_CHANNEL, duty);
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

void sendStatus() {
  Serial.print("{\"type\":\"status\",\"fw\":\"BTU_KANAL_V1\",\"pin\":");
  Serial.print(chutePin);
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
  Serial.print(",\"state\":\"");
  Serial.print(stateText);
  Serial.println("\"}");
}

bool checkAbort() {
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

bool moveLidSmooth(int fromAngle, int toAngle, int dMs, int mask = 3) {
  fromAngle = constrain(fromAngle, 0, 180);
  toAngle = constrain(toAngle, 0, 180);
  int dir = (toAngle >= fromAngle) ? 1 : -1;
  for (int a = fromAngle; dir > 0 ? (a <= toAngle) : (a >= toAngle); a += dir) {
    if (checkAbort()) return false;
    writeLidAngle(a, mask);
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
  } else if (line.equalsIgnoreCase("LIDCYCLE") || line.equalsIgnoreCase("LID1CYCLE") || line.equalsIgnoreCase("LID2CYCLE")) {
    int mask = line.equalsIgnoreCase("LID1CYCLE") ? 1 : (line.equalsIgnoreCase("LID2CYCLE") ? 2 : 3);
    if (lidClosedAngle == lidOpenAngle) {
      stateText = "ONCE KAPAK HEDEFLERINI AYARLAYIN";
      sendStatus();
      return;
    }
    stateText = "KAPAK ACILIYOR...";
    sendStatus();
    if (!moveLidSmooth(lidAngle, lidOpenAngle, lidStepMs, mask)) return;
    stateText = "BEKLENIYOR...";
    sendStatus();
    uint32_t w0 = millis();
    while (millis() - w0 < (uint32_t)lidHoldMs) {
      if (checkAbort()) return;
      delay(15);
    }
    stateText = "KAPAK KAPATILIYOR...";
    sendStatus();
    if (!moveLidSmooth(lidAngle, lidClosedAngle, lidStepMs, mask)) return;
    if (!finishLidClose()) return;
    stateText = "KAPAK CEVRIMI TAMAMLANDI";
    sendStatus();
  } else if (line.equalsIgnoreCase("LIDOPEN") || line.equalsIgnoreCase("LIDCLOSE")) {
    int target = line.equalsIgnoreCase("LIDOPEN") ? lidOpenAngle : lidClosedAngle;
    if (!moveLidSmooth(lidAngle, target, lidStepMs)) return;
    if (line.equalsIgnoreCase("LIDCLOSE") && !finishLidClose()) return;
    stateText = "KAPAK HEDEFI GONDERILDI";
    sendStatus();
  }
}

void setup() {
  Serial.begin(115200);
  ledcSetup(CHUTE_CHANNEL, PWM_FREQ, PWM_RES);
  ledcSetup(LID_CHANNEL, PWM_FREQ, PWM_RES);
  ledcSetup(LID2_CHANNEL, PWM_FREQ, PWM_RES);
  ledcAttachPin(chutePin, CHUTE_CHANNEL);
  ledcAttachPin(lidPin, LID_CHANNEL);
  ledcAttachPin(lid2Pin, LID2_CHANNEL);
  ledcWrite(CHUTE_CHANNEL, 0);
  ledcWrite(LID_CHANNEL, 0);
  ledcWrite(LID2_CHANNEL, 0);
  delay(200);
  sendStatus();
}

void loop() {
  if (Serial.available()) {
    handleCommand(Serial.readStringUntil('\n'));
  }
  delay(10);
}
