#include <Arduino.h>
#include <cstring>
#include <cstdlib>

// Unloaded single-servo bench test. External 5V supply, common ground.
// No PWM until an explicit command; 5-second command timeout.
// CLOSE/OPEN are unloaded calibration references, not measured physical angles.
constexpr int SERVO_PIN = 26;
constexpr int CHANNEL = 0;
constexpr uint32_t TIMEOUT_MS = 5000;
// Nominal 16-degree steps using the initial 1000 us / 90 degree model.
// These references need individual measurement on the actual MG995/channel.
constexpr int BIN_PULSE_US[] = {1144, 1322, 1500, 1678, 1856};
bool armed = false;
bool pwmConfigured = false;
int pulseUs = 0;
uint32_t lastCommand = 0;
char command[32];
size_t used = 0;
bool discard = false;

void stopServo() {
  // Keep the configured GPIO matrix route between cycles. Zero duty produces
  // no servo pulses; rebuilding/detaching the route is unnecessary for STOP.
  if (pwmConfigured) {
    ledcWrite(CHANNEL, 0);
  } else {
    pinMode(SERVO_PIN, OUTPUT);
    digitalWrite(SERVO_PIN, LOW);
  }
  armed = false;
  pulseUs = 0;
}

void report() {
  Serial.printf("BTU_SERVO_TEST pin=26 armed=%d pulse_us=%d timeout_ms=5000\n",
                armed, pulseUs);
}

void writePulse(int us) {
  pulseUs = constrain(us, 500, 2000);
  ledcWrite(CHANNEL, uint32_t(pulseUs) * 65535 / 20000);
  lastCommand = millis();
  report();
}

bool enablePwm() {
  if (!pwmConfigured) {
    if (ledcSetup(CHANNEL, 50, 16) == 0) {
      Serial.println("ERR PWM setup");
      return false;
    }
    ledcWrite(CHANNEL, 0);
    ledcAttachPin(SERVO_PIN, CHANNEL);
    pwmConfigured = true;
  }
  armed = true;
  return true;
}

void handleCommand() {
  if (!strcmp(command, "STATUS")) { report(); return; }
  if (!strcmp(command, "CAPS")) {
    Serial.println("BTU_SERVO_CAPS lid_presets=1 close_us=1000 open_us=2000");
    return;
  }
  if (!strcmp(command, "LID_ANGLES")) {
    Serial.println("BTU_SERVO_LID angles=30,45,90 close_us=1000 pulses_us=1333,1500,2000");
    return;
  }
  if (!strcmp(command, "LID_STEPS")) {
    Serial.println("BTU_SERVO_STEPS angles=10,20,30,40 close_us=1000 pulses_us=1111,1222,1333,1444");
    return;
  }
  if (!strcmp(command, "PULSE_CAPS")) {
    Serial.println("BTU_SERVO_PULSE min_us=500 max_us=2000");
    return;
  }
  if (command[0] == 'P') {
    // Strict absolute target; no automatic sweep or relative motion.
    const char* digits = command + 1;
    bool numeric = *digits != 0;
    for (const char* p = digits; *p; ++p) {
      if (*p < '0' || *p > '9') numeric = false;
    }
    long target = numeric ? strtol(digits, nullptr, 10) : 0;
    if (target < 500 || target > 2000) {
      Serial.println("ERR pulse range");
      return;
    }
    if (!enablePwm()) return;
    writePulse(int(target));
    return;
  }
  const int lidAngles[] = {10, 20, 30, 40, 45, 90};
  const int lidPulses[] = {1111, 1222, 1333, 1444, 1500, 2000};
  for (size_t i = 0; i < 6; ++i) {
    char target[5];
    snprintf(target, sizeof(target), "L%d", lidAngles[i]);
    if (!strcmp(command, target)) {
      if (!enablePwm()) return;
      writePulse(lidPulses[i]);
      return;
    }
  }
  if (!strcmp(command, "BIN_CAPS")) {
    Serial.println("BTU_SERVO_BINS positions=5 nominal_step_deg=16 pulses_us=1144,1322,1500,1678,1856");
    return;
  }
  if (!strcmp(command, "STOP")) { stopServo(); report(); return; }
  if (!strcmp(command, "ARM")) {
    if (!enablePwm()) return;
    writePulse(1500);
    return;
  }
  if (!strcmp(command, "CLOSE") || !strcmp(command, "OPEN")) {
    if (!enablePwm()) return;
    // Go straight to the reference, without first moving through centre.
    writePulse(!strcmp(command, "CLOSE") ? 1000 : 2000);
    return;
  }
  if (command[0] == 'B' && command[1] >= '1' && command[1] <= '5' && command[2] == 0) {
    if (!enablePwm()) return;
    writePulse(BIN_PULSE_US[command[1] - '1']);
    return;
  }
  if (!strcmp(command, "CENTER") || !strcmp(command, "LEFT") || !strcmp(command, "RIGHT")) {
    if (!armed) { Serial.println("ERR not armed"); return; }
    writePulse(!strcmp(command, "LEFT") ? 1400 : !strcmp(command, "RIGHT") ? 1600 : 1500);
    return;
  }
  Serial.println("ERR command: STATUS CAPS BIN_CAPS ARM CENTER LEFT RIGHT CLOSE OPEN L10 L20 L30 L40 L45 L90 B1..B5 STOP");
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
