#include <Arduino.h>
#include <algorithm>
#include <cstring>

// USB-powered diagnostic only. No servo output.
// DC+ -> 2k -> P34 junction -> 1k -> DC-/ESP32 GND.
constexpr int INPUT_PIN = 34;
char command[24];
size_t used = 0;
bool discard = false;

void report() {
  Serial.println("BTU_DC_VOLTAGE fw=divider_20261126 input=34 top_ohm=2000 bottom_ohm=1000 PWM_disabled=1");
}

void readVoltage() {
  uint32_t values[31];
  analogSetPinAttenuation(INPUT_PIN, ADC_11db);
  analogReadMilliVolts(INPUT_PIN);  // Discard the first conversion.
  for (auto &value : values) {
    value = analogReadMilliVolts(INPUT_PIN);
    delay(3);
  }
  std::sort(values, values + 31);
  // An estimate, assuming the stated resistors; not a calibrated multimeter.
  // Do not turn saturation or a near-zero offset into a supply-voltage claim.
  const bool validEstimate = values[15] > 200 && values[30] < 3100;
  const long estimatedSupply = validEstimate ? long(values[15]) * 3 : -1;
  Serial.printf("BTU_DC_READ input_median_mv=%lu input_min_mv=%lu input_max_mv=%lu estimated_supply_mv=%ld estimate_valid=%d samples=31 PWM_disabled=1\n",
                (unsigned long)values[15], (unsigned long)values[0],
                (unsigned long)values[30], estimatedSupply, validEstimate);
}

void handleCommand() {
  if (!strcmp(command, "READ")) { readVoltage(); return; }
  if (!strcmp(command, "STATUS")) { report(); return; }
  Serial.println("ERR command: STATUS READ");
}

void setup() {
  pinMode(26, OUTPUT);
  digitalWrite(26, LOW);
  pinMode(INPUT_PIN, INPUT);
  Serial.begin(115200);
  report();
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
