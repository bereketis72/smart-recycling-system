#include <Arduino.h>
#include <cstring>
#include <driver/gpio.h>

// USB-only diagnostic: connect P26 to P34, no servo or external 5V supply.
constexpr int PWM_PIN = 26;
constexpr int INPUT_PIN = 34;
constexpr int PWM_CHANNEL = 0;
char command[24];
size_t used = 0;
bool discard = false;
bool pwmConfigured = false;

void disablePwm() {
  if (pwmConfigured) {
    ledcWrite(PWM_CHANNEL, 0);
    ledcDetachPin(PWM_PIN);
  }
  pinMode(PWM_PIN, OUTPUT);
  digitalWrite(PWM_PIN, LOW);
}

void checkPwm() {
  const double frequency = ledcSetup(PWM_CHANNEL, 50, 16);
  if (frequency == 0) {
    disablePwm();
    Serial.println("BTU_PWM_CHECK FAIL setup; PWM disabled");
    return;
  }
  pwmConfigured = true;
  ledcWrite(PWM_CHANNEL, 0);
  ledcAttachPin(PWM_PIN, PWM_CHANNEL);
  bool allPassed = true;
  for (int requested : {1400, 1500, 1600}) {
    ledcWrite(PWM_CHANNEL, uint32_t(requested) * 65535 / 20000);
    delay(45);
    unsigned long totalHigh = 0, totalPeriod = 0;
    unsigned long minHigh = 30000, maxHigh = 0;
    int valid = 0;
    for (int n = 0; n < 8; ++n) {
      // pulseIn skips an already-started pulse before measuring the next one.
      // A LOW measurement at 50 Hz can therefore need nearly two full periods.
      const unsigned long high = pulseIn(INPUT_PIN, HIGH, 60000);
      const unsigned long low = pulseIn(INPUT_PIN, LOW, 60000);
      if (high == 0 || low == 0) continue;
      ++valid;
      totalHigh += high;
      totalPeriod += high + low;
      minHigh = min(minHigh, high);
      maxHigh = max(maxHigh, high);
    }
    const unsigned long meanHigh = valid ? totalHigh / valid : 0;
    const unsigned long meanPeriod = valid ? totalPeriod / valid : 0;
    const bool passed = valid == 8 && minHigh >= unsigned(requested - 80) &&
                        maxHigh <= unsigned(requested + 80) &&
                        meanPeriod >= 19000 && meanPeriod <= 21000;
    allPassed = allPassed && passed;
    Serial.printf("BTU_PWM_SAMPLE requested_us=%d valid=%d/8 high_us=%lu min_us=%lu max_us=%lu period_us=%lu result=%s\n",
                  requested, valid, meanHigh, valid ? minHigh : 0, maxHigh,
                  meanPeriod, passed ? "PASS" : "FAIL");
  }
  disablePwm();
  Serial.printf("BTU_PWM_CHECK result=%s output=26 input=34 PWM_disabled=1\n",
                allPassed ? "PASS" : "FAIL");
}

void checkLevels() {
  disablePwm();
  // Enable the output pad's input buffer too, so its own level is observable.
  gpio_set_direction(gpio_num_t(PWM_PIN), GPIO_MODE_INPUT_OUTPUT);
  int lowInput = 0, highInput = 0, lowOutput = 0, highOutput = 0;
  for (int n = 0; n < 8; ++n) {
    digitalWrite(PWM_PIN, LOW);
    delay(3);
    lowInput += digitalRead(INPUT_PIN);
    lowOutput += digitalRead(PWM_PIN);
    digitalWrite(PWM_PIN, HIGH);
    delay(3);
    highInput += digitalRead(INPUT_PIN);
    highOutput += digitalRead(PWM_PIN);
  }
  disablePwm();
  Serial.printf("BTU_LEVEL_CHECK output_low_high_count=%d/8 output_high_high_count=%d/8 input_low_high_count=%d/8 input_high_high_count=%d/8 result=%s PWM_disabled=1\n",
                lowOutput, highOutput, lowInput, highInput,
                lowOutput == 0 && highOutput == 8 && lowInput == 0 && highInput == 8 ? "PASS" : "FAIL");
}

void handleCommand() {
  if (!strcmp(command, "CHECK")) { checkPwm(); return; }
  if (!strcmp(command, "LEVELS")) { checkLevels(); return; }
  if (!strcmp(command, "STOP")) { disablePwm(); }
  else if (strcmp(command, "STATUS")) {
    Serial.println("ERR command: STATUS CHECK LEVELS STOP");
    return;
  }
  Serial.println("BTU_PWM_LOOPBACK fw=loopback_20261126 output=26 input=34 PWM_disabled=1");
}

void setup() {
  pinMode(PWM_PIN, OUTPUT);
  digitalWrite(PWM_PIN, LOW);
  pinMode(INPUT_PIN, INPUT);
  Serial.begin(115200);
  Serial.println("BTU_PWM_LOOPBACK fw=loopback_20261126 output=26 input=34 PWM_disabled=1");
}

void loop() {
  for (int n = 0; n < 32 && Serial.available(); ++n) {
    const char ch = char(Serial.read());
    if (ch == '\n') {
      if (!discard) { command[used] = 0; handleCommand(); }
      used = 0;
      discard = false;
    } else if (ch != '\r' && !discard) {
      if (used >= sizeof(command) - 1) { discard = true; used = 0; }
      else command[used++] = ch;
    }
  }
  delay(1);
}
