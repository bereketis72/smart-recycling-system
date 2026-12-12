#include <Arduino.h>

static const int CHUTE_CHANNEL = 0;
static const int PWM_FREQ = 50;
static const int PWM_RES = 16;

int chutePin = 25;
bool chuteArmed = false;
int chuteAngle = 90;
int chutePulseUs = 0;
int activeBin = 3;
int binAngles[5] = {58, 74, 90, 106, 122};
int minPulseUs = 500;
int maxPulseUs = 2400;
int stepDelayMs = 22;
bool holdPosition = false;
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

void stopChute() {
  ledcWrite(CHUTE_CHANNEL, 0);
  chutePulseUs = 0;
  chuteArmed = false;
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
  }
}

void setup() {
  Serial.begin(115200);
  ledcSetup(CHUTE_CHANNEL, PWM_FREQ, PWM_RES);
  ledcAttachPin(chutePin, CHUTE_CHANNEL);
  ledcWrite(CHUTE_CHANNEL, 0);
  delay(200);
  sendStatus();
}

void loop() {
  if (Serial.available()) {
    handleCommand(Serial.readStringUntil('\n'));
  }
  delay(10);
}
