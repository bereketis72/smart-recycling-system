#include <Arduino.h>

// ============================================================================
// ESP32 Hazne Kapağı Servo Kontrol Yazılımı (Canlı Ekran Bağlantılı)
// ============================================================================
static const int PWM_CHANNEL = 0;
static const int PWM_FREQ = 50;      // 50 Hz standart servo frekansı (20.000 us periyot)
static const int PWM_RESOLUTION = 16; // 16-bit çözünürlük (0..65535)

int servoPin = 26;         // Varsayılan ESP32 servo sinyal pini (P26)
bool isArmed = false;      // PWM sinyali aktif mi?
int currentAngle = 126;     // Mevcut açı (derece)
int currentPulseUs = 0;    // Mevcut PWM darbe genişliği (mikrosaniye)

// Ayarlanabilir parametreler (Ekran üzerinden anlık değiştirilebilir)
int closedAngle = 126;     // Kullanici tarafindan secilen kapali hedef
int openAngle = 55;        // Kullanici tarafindan secilen acik hedef
int holdOpenMs = 3000;     // Açıldıktan sonra bekleme süresi (3000 ms = 3 sn)
int stepDelayMs = 20;      // Her 1 derecelik adım arası bekleme (ms) - yumuşak ve torklu hareket
bool holdAfterClose = true;// Kapandıktan sonra kapağı tutmaya devam etsin mi?

String stateText = "HAZIR (BEKLEMEDE)";

// Açıyı (0-180) mikrosaniyeye (500-2400 us) çevirir
int angleToPulseUs(int angle) {
  angle = constrain(angle, 0, 180);
  return map(angle, 0, 180, 500, 2400);
}

// Mikrosaniyeyi 16-bit LEDC duty değerine çevirip servoya uygular
void writeServoAngle(int angle) {
  angle = constrain(angle, 0, 180);
  currentAngle = angle;
  currentPulseUs = angleToPulseUs(angle);
  if (!isArmed) {
    ledcAttachPin(servoPin, PWM_CHANNEL);
    isArmed = true;
  }
  uint32_t duty = (uint32_t)((currentPulseUs * 65535UL) / 20000UL);
  ledcWrite(PWM_CHANNEL, duty);
}

// Servonun PWM sinyalini tamamen keser (Acil durdurma / serbest bırakma)
void stopServo() {
  ledcWrite(PWM_CHANNEL, 0);
  currentPulseUs = 0;
  isArmed = false;
  stateText = "DURDURULDU (SINYAL KAPALI)";
}

// Durum bilgisini JSON olarak ekrana gönderir
void sendStatus() {
  Serial.print("{\"type\":\"status\",\"fw\":\"BTU_SERVO_SCREEN_V1\",\"pin\":");
  Serial.print(servoPin);
  Serial.print(",\"armed\":");
  Serial.print(isArmed ? "true" : "false");
  Serial.print(",\"angle\":");
  Serial.print(currentAngle);
  Serial.print(",\"pulse_us\":");
  Serial.print(currentPulseUs);
  Serial.print(",\"closed_angle\":");
  Serial.print(closedAngle);
  Serial.print(",\"open_angle\":");
  Serial.print(openAngle);
  Serial.print(",\"hold_ms\":");
  Serial.print(holdOpenMs);
  Serial.print(",\"step_ms\":");
  Serial.print(stepDelayMs);
  Serial.print(",\"hold_close\":");
  Serial.print(holdAfterClose ? "true" : "false");
  Serial.print(",\"state\":\"");
  Serial.print(stateText);
  Serial.println("\"}");
}

// Yumuşak hareket sırasında seri porttan STOP gelirse anında durdurur
bool checkAbortCommand() {
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.equalsIgnoreCase("STOP")) {
      stopServo();
      sendStatus();
      return true;
    }
  }
  return false;
}

// Başlangıç açısından hedef açıya 1'er derece adımlarla yumuşak geçiş yapar
bool moveSmooth(int targetAngle, int delayPerDegree) {
  targetAngle = constrain(targetAngle, 0, 180);
  delayPerDegree = constrain(delayPerDegree, 2, 100);

  if (!isArmed) {
    writeServoAngle(currentAngle);
    delay(20);
  }

  if (currentAngle < targetAngle) {
    for (int a = currentAngle; a <= targetAngle; a++) {
      if (checkAbortCommand()) return false;
      writeServoAngle(a);
      delay(delayPerDegree);
    }
  } else if (currentAngle > targetAngle) {
    for (int a = currentAngle; a >= targetAngle; a--) {
      if (checkAbortCommand()) return false;
      writeServoAngle(a);
      delay(delayPerDegree);
    }
  } else {
    writeServoAngle(targetAngle);
  }
  return true;
}

// Kapak Aç -> 3 Saniye Bekle -> Kapak Kapat tam döngüsü
void runCycle() {
  stateText = "KAPAK ACILIYOR...";
  sendStatus();
  if (!moveSmooth(openAngle, stepDelayMs)) return;

  stateText = "KAPAK ACIK (3 SN BEKLENIYOR)";
  sendStatus();

  uint32_t startWait = millis();
  while (millis() - startWait < (uint32_t)holdOpenMs) {
    if (checkAbortCommand()) return;
    delay(25);
  }

  stateText = "KAPAK KAPATILIYOR...";
  sendStatus();
  // Kapatırken biraz daha kontrollü/torklu çekmesi için adım süresini hafif artırıyoruz
  int closeStepMs = max(stepDelayMs, 20);
  if (!moveSmooth(closedAngle, closeStepMs)) return;

  if (!holdAfterClose) {
    delay(250);
    stopServo();
    stateText = "KAPANDI (SINYAL KESILDI)";
  } else {
    stateText = "KAPANDI (TUTULUYOR)";
  }
  sendStatus();
}

void handleCommand(String line) {
  line.trim();
  if (line.length() == 0) return;

  if (line.equalsIgnoreCase("STATUS")) {
    sendStatus();
  }
  else if (line.equalsIgnoreCase("STOP")) {
    stopServo();
    sendStatus();
  }
  else if (line.equalsIgnoreCase("OPEN")) {
    stateText = "KAPAK ACILIYOR...";
    sendStatus();
    if (moveSmooth(openAngle, stepDelayMs)) {
      stateText = "KAPAK ACIK";
      sendStatus();
    }
  }
  else if (line.equalsIgnoreCase("CLOSE")) {
    stateText = "KAPAK KAPATILIYOR...";
    sendStatus();
    int closeStepMs = max(stepDelayMs, 20);
    if (moveSmooth(closedAngle, closeStepMs)) {
      if (!holdAfterClose) {
        delay(250);
        stopServo();
        stateText = "KAPANDI (SINYAL KESILDI)";
      } else {
        stateText = "KAPANDI (TUTULUYOR)";
      }
      sendStatus();
    }
  }
  else if (line.equalsIgnoreCase("CYCLE")) {
    runCycle();
  }
  else if (line.startsWith("GOTO ")) {
    int target = line.substring(5).toInt();
    stateText = "HEDEF ACIYA GIDILIYOR...";
    sendStatus();
    if (moveSmooth(target, stepDelayMs)) {
      stateText = "HEDEF ACIDA TUTULUYOR";
      sendStatus();
    }
  }
  else if (line.startsWith("PIN ")) {
    int newPin = line.substring(4).toInt();
    if (newPin >= 0 && newPin <= 33) {
      stopServo();
      ledcDetachPin(servoPin);
      servoPin = newPin;
      ledcAttachPin(servoPin, PWM_CHANNEL);
      stateText = "PIN DEGISTIRILDI";
    }
    sendStatus();
  }
  else if (line.startsWith("CONFIG ")) {
    // Format: CONFIG <closedAngle> <openAngle> <holdOpenMs> <stepDelayMs> <holdAfterClose:1/0>
    int cA, oA, hMs, sMs, hClose;
    int parsed = sscanf(line.c_str(), "CONFIG %d %d %d %d %d", &cA, &oA, &hMs, &sMs, &hClose);
    if (parsed >= 4) {
      closedAngle = constrain(cA, 0, 180);
      openAngle = constrain(oA, 0, 180);
      holdOpenMs = constrain(hMs, 200, 30000);
      stepDelayMs = constrain(sMs, 2, 100);
      if (parsed >= 5) {
        holdAfterClose = (hClose != 0);
      }
      stateText = "AYARLAR GUNCELLENDI";
    }
    sendStatus();
  }
}

void setup() {
  Serial.begin(115200);
  ledcSetup(PWM_CHANNEL, PWM_FREQ, PWM_RESOLUTION);
  ledcAttachPin(servoPin, PWM_CHANNEL);
  ledcWrite(PWM_CHANNEL, 0); // Başlangıçta servoyu zorlamamak için sinyal kapalı başlar
  delay(200);
  sendStatus();
}

void loop() {
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    handleCommand(line);
  }
  delay(10);
}
