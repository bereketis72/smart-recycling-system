#include <Arduino.h>
#include <cstring>

// Unloaded single-servo bench test. External 5V supply, common ground.
// No PWM until ARM; narrow initial range and 5-second command timeout.
constexpr int SERVO_PIN = 26;
constexpr int CHANNEL = 0;
constexpr uint32_t TIMEOUT_MS = 5000;
bool armed = false;
int pulseUs = 0;
uint32_t lastCommand = 0;
char command[32];
size_t used = 0;
bool discard = false;

void stopServo() {
  if (armed) {
    ledcWrite(CHANNEL, 0);
    ledcDetachPin(SERVO_PIN);
  }
  pinMode(SERVO_PIN, OUTPUT);
  digitalWrite(SERVO_PIN, LOW);
  armed = false;
  pulseUs = 0;
}

void report() {
  Serial.printf("BTU_SERVO_TEST pin=26 armed=%d pulse_us=%d timeout_ms=5000\n",
                armed, pulseUs);
}

void writePulse(int us) {
  pulseUs = constrain(us, 1400, 1600);
  ledcWrite(CHANNEL, uint32_t(pulseUs) * 65535 / 20000);
  lastCommand = millis();
  report();
}

void handleCommand() {
  if (!strcmp(command, "STATUS")) { report(); return; }
  if (!strcmp(command, "STOP")) { stopServo(); report(); return; }
  if (!strcmp(command, "ARM")) {
    if (!armed) {
      ledcSetup(CHANNEL, 50, 16);
      ledcWrite(CHANNEL, 0);
      ledcAttachPin(SERVO_PIN, CHANNEL);
      armed = true;
    }
    writePulse(1500);
    return;
  }
  if (!strcmp(command, "CENTER") || !strcmp(command, "LEFT") || !strcmp(command, "RIGHT")) {
    if (!armed) { Serial.println("ERR not armed"); return; }
    writePulse(!strcmp(command, "LEFT") ? 1400 : !strcmp(command, "RIGHT") ? 1600 : 1500);
    return;
  }
  Serial.println("ERR command: STATUS ARM CENTER LEFT RIGHT STOP");
}

void setup() {
  stopServo();
  Serial.begin(115200);
  Serial.println("BTU_SERVO_TEST ready; PWM disabled; external power required");
  report();
}

void loop() {
  // Check timeout even when serial input is continuous.
  if (armed && uint32_t(millis() - lastCommand) >= TIMEOUT_MS) {
    stopServo();
    Serial.println("BTU_SERVO_TEST auto-stop");
  }
  // Bound work per iteration so malformed input cannot delay auto-stop.
  for (int n = 0; n < 32 && Serial.available(); ++n) {
    char ch = char(Serial.read());
    if (ch == '\n') {
      if (!discard) { command[used] = 0; handleCommand(); }
      used = 0; discard = false;
    } else if (ch != '\r' && !discard) {
      if (used >= sizeof(command) - 1) { discard = true; used = 0; }
      else command[used++] = ch;
    }
  }
  delay(1);
}
